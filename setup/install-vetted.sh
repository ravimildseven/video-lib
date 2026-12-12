#!/usr/bin/env bash
# Install a vetted tool at the exact commit that was reviewed, instead of `curl | sh` or `npx skills add`
# (both fetch whatever is on main today, which nobody has read).
#
#   bash setup/install-vetted.sh --list
#   bash setup/install-vetted.sh animate lemo-opuscar        # clone + link the skill into ~/.claude/skills
#   bash setup/install-vetted.sh --no-link dissect           # clone only
#   bash setup/install-vetted.sh --uninstall animate         # remove the link (the clone stays)
#
# Clones go to $VIDEO_TOOLS (default ~/video-tools/<name>). Skills are symlinked into $CLAUDE_SKILLS
# (default ~/.claude/skills/<name>). A pack (skill path ending in /*) links every skill folder in it. Nothing else is installed: each tool's own dependencies are listed in
# VETTING.md and installed by you, when you choose. No remote script is executed by this file.
set -euo pipefail
export GIT_LFS_SKIP_SMUDGE=1   # do not pull large test media

HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
LIST="$HERE/vetted.tsv"
TOOLS="${VIDEO_TOOLS:-$HOME/video-tools}"
SKILLS="${CLAUDE_SKILLS:-$HOME/.claude/skills}"
link=1; mode=install; names=()

for a in "$@"; do
  case "$a" in
    --list) mode=list ;;
    --no-link) link=0 ;;
    --uninstall) mode=uninstall ;;
    -h|--help) sed -n '2,12p' "$0" | sed 's/^# \{0,1\}//'; exit 0 ;;
    -*) echo "unknown flag: $a" >&2; exit 2 ;;
    *) names+=("$a") ;;
  esac
done

row() { awk -F'\t' -v n="$1" '!/^#/ && $1==n' "$LIST"; }

if [[ $mode == list ]]; then
  awk -F'\t' '!/^#/ && NF { printf "%-22s %-18s %s  (%s)\n", $1, $6, $2, $5 }' "$LIST"; exit 0
fi
[[ ${#names[@]} -gt 0 ]] || { echo "name at least one tool (see --list)" >&2; exit 2; }

for n in "${names[@]}"; do
  r="$(row "$n")"; [[ -n $r ]] || { echo "not in vetted.tsv: $n" >&2; exit 1; }
  IFS=$'\t' read -r name repo sha skillpath licence verdict <<<"$r"
  dest="$TOOLS/$name"

  if [[ $mode == uninstall ]]; then
    if [[ $skillpath == */\* ]]; then
      for l in "$SKILLS"/*; do
        [[ -L $l && $(readlink "$l") == "$dest/"* ]] && { rm "$l"; echo "unlinked $l"; }
      done
    elif [[ -L $SKILLS/$name ]]; then rm "$SKILLS/$name"; echo "unlinked $SKILLS/$name"; else echo "no link at $SKILLS/$name"; fi
    continue
  fi

  echo "== $name  ($repo @ ${sha:0:12}, $licence, $verdict)"
  if [[ -d $dest/.git ]]; then
    git -C "$dest" fetch --quiet --depth 1 origin "$sha"
  else
    mkdir -p "$dest"
    git -C "$dest" init --quiet
    git -C "$dest" remote add origin "https://github.com/$repo.git"
    git -C "$dest" fetch --quiet --depth 1 origin "$sha"
  fi
  git -C "$dest" checkout --quiet --detach "$sha"
  got="$(git -C "$dest" rev-parse HEAD)"
  [[ $got == "$sha" ]] || { echo "commit mismatch in $dest: $got" >&2; exit 1; }
  echo "   checked out $dest at $sha"

  if [[ $link == 1 && $skillpath == */\* ]]; then
    mkdir -p "$SKILLS"
    for src in "$dest/${skillpath%/\*}"/*/; do
      src="${src%/}"; s="$(basename "$src")"
      [[ -f $src/SKILL.md ]] || continue
      if [[ -e $SKILLS/$s && ! -L $SKILLS/$s ]]; then
        echo "   skip link: $SKILLS/$s exists and is not a link (move it aside first)" >&2
      else
        ln -sfn "$src" "$SKILLS/$s"; echo "   linked $SKILLS/$s -> $src"
      fi
    done
  elif [[ $link == 1 && $skillpath != "-" ]]; then
    src="$dest/$skillpath"; src="${src%/.}"
    [[ -f $src/SKILL.md ]] || { echo "   no SKILL.md at $src" >&2; exit 1; }
    mkdir -p "$SKILLS"
    if [[ -e $SKILLS/$name && ! -L $SKILLS/$name ]]; then
      echo "   skip link: $SKILLS/$name exists and is not a link (move it aside first)" >&2
    else
      ln -sfn "$src" "$SKILLS/$name"; echo "   linked $SKILLS/$name -> $src"
    fi
  fi

  case "$name" in
    lemo-opuscar)
      echo "   NOTE: point the skill at this pinned clone so its setup.sh does not fetch main:"
      echo "         export LEMO_OPUSCAR_HOME=\"$dest\"   (add to your shell profile)" ;;
    hyperframes)
      echo "   NOTE: HyperFrames is used through its npm CLI pinned in each project (npx hyperframes@0.10.7)."
      echo "         Telemetry is ON by default: export HYPERFRAMES_NO_TELEMETRY=1 DO_NOT_TRACK=1" ;;
    dissect)
      echo "   NOTE: run with uv (installs ~600 MB of Python packages + a whisper model on first run)." ;;
    pixelfx)
      echo "   NOTE: its last step offers to publish on patch.gg (installs the pch CLI). Say no: it goes public."
      echo "         The Patch Pixel font in gallery/fonts is not MIT." ;;
    video-shotcraft)
      echo "   NOTE: ~100 MB. Don't give publish/upload_post.py an API key unless you mean to post." ;;
    mcp-for-blender)
      echo "   NOTE: not a skill. Run the server from this clone: uv run --frozen mcp-for-blender"
      echo "         Telemetry is ON by default: export DISABLE_TELEMETRY=true BLENDERMCP_NO_UPDATE_CHECK=1"
      echo "         Paid generators (generate_3d/image/video) need an estimate and a yes first." ;;
    anidoodle)
      echo "   NOTE: first render: cd skills/anidoodle/engine && npm ci --ignore-scripts (plus @esbuild/<platform> if skipped)."
      echo "         Narration (ElevenLabs/OpenAI/Gemini) and the sound pack download are opt-in. Not the plugin marketplace: it tracks main." ;;
    make-the-film)
      echo "   NOTE: a method, no code. Needs ffmpeg/ffprobe. Not for KYI or any character rig. No channel attached."
      echo "         Its companion colab-gpu (rented GPU) is NOT vetted: don't install it or rent compute without a yes." ;;
    youtube-agent-skill)
      echo "   NOTE: 11 skills, linked together (helpers import siblings). Drafts only: nothing posts or logs in."
      echo "         No channel attached. Don't create ~/.claude/youtube/voice.md: one global voice would override"
      echo "         each channel's own skill (hasthipeel-content, rupee-tales). Give the channel's voice per run."
      echo "         /yt-viral: use a small manual list or vidIQ outliers, not yt-dlp at volume." ;;
    flow-mcp)
      echo "   NOTE: an MCP server, not a skill. Build: cd $dest && npm ci --ignore-scripts && npm run build"
      echo "         Spends real Flow credits on your Google account. One account only (never flow_accounts add),"
      echo "         max_credits stays at 25, quote and a yes before any clip. Skip Kokoro (never call flow_narrate)."
      echo "         Close its Chrome when idle (debug port 9333). See tools/flow-test/RUNBOOK.md." ;;
    react-three-rapier)
      echo "   NOTE: a library; use it from npm (@react-three/rapier@2.2.0). See tools/physics/." ;;
  esac
done
