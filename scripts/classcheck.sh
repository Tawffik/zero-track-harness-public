#!/bin/sh
# classcheck.sh - step 0 of the lab: does this class pay at 25+ installs?
# Run before a plugin is installed, before a lab is stood up, before anything is proved.
# Usage: classcheck.sh <class-key>       keys: run with no argument to list them
# Exit: 0 pays (prove it) | 3 does not pay (stop, write nothing) | 2 unknown key (name it properly)
set -u
if [ $# -ne 1 ]; then
  cat <<'TXT'
classes that pay at 25+ active installs:
  option-update    arbitrary option update  (the option NAME comes from the request)
  file-upload      arbitrary file upload    (attacker-chosen file lands on disk)
  file-delete      arbitrary file delete    (attacker-chosen path is removed)
  auth-bypass      authentication bypass / privilege escalation to admin

classes that do not pay, whatever the proof:
  disclosure       private / draft / pending / password-protected post or restricted content
  ssrf  xss  csrf  open-redirect  info-leak  missing-nonce  missing-authorization-without-impact
TXT
  exit 2
fi
case "$1" in
  option-update|file-upload|file-delete|auth-bypass)
    echo "PAYS: $1 - prove it. Wordfence and Patchstack both carry these at 25+ installs."; exit 0 ;;
  disclosure)
    echo "DOES NOT PAY: disclosure. Wordfence excludes 'Private/Hidden/Draft/Pending/Password Protected Post Access'; Patchstack rule 4.4 excludes private/draft/restricted content disclosure. Stop: no lab, no write-up."; exit 3 ;;
  ssrf|xss|csrf|open-redirect|info-leak|missing-nonce)
    echo "DOES NOT PAY: $1 is outside the four classes that pay at 25+ installs. Stop: no lab, no write-up."; exit 3 ;;
  missing-authorization-without-impact)
    echo "DOES NOT PAY: missing authorization with no arbitrary write, upload, delete or admin escalation is not one of the four classes. It belongs in a vendor note, not a filing."; exit 3 ;;
  *)
    echo "UNKNOWN CLASS: '$1'. Name the class in terms of what the attacker gains, then re-run. If it is not one of the four, the answer is stop."; exit 2 ;;
esac
