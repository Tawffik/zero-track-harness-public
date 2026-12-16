#!/bin/bash
# Rebuild the cloud toolchain in a fresh sandbox. Idempotent. Run, then: export PATH="$HOME/.local/bin:$PATH"
set -u
L=$HOME/.local/share/cloud-tools; mkdir -p $L/dl $L/pkg $L/venvs $L/git $HOME/.local/bin
export PATH=$HOME/.local/bin:$PATH
gh() { python3 - "$@" <<'PY'
import json,re,sys,os,urllib.request,tarfile,zipfile,gzip,shutil
repo,pat=sys.argv[1],sys.argv[2]
L=os.path.expanduser("~/.local/share/cloud-tools")
d=json.load(urllib.request.urlopen(urllib.request.Request(f"https://api.github.com/repos/{repo}/releases/latest",headers={"User-Agent":"c"}),timeout=30))
a=[x for x in d["assets"] if re.search(pat,x["name"])]
if not a: print("NOASSET",repo); sys.exit(1)
p=os.path.join(L,"dl",a[0]["name"])
if not os.path.exists(p): urllib.request.urlretrieve(a[0]["browser_download_url"],p)
out=os.path.join(L,"pkg",repo.split("/")[1]); os.makedirs(out,exist_ok=True)
if p.endswith(".tar.gz"):
    with tarfile.open(p) as t: t.extractall(out)
elif p.endswith(".zip"):
    with zipfile.ZipFile(p) as z: z.extractall(out)
elif p.endswith(".gz"):
    with gzip.open(p,"rb") as f, open(os.path.join(out,a[0]["name"][:-3]),"wb") as o: shutil.copyfileobj(f,o)
print("ok",a[0]["name"])
PY
}
venv() { n=$1; shift; v=$L/venvs/$n; [ -x $v/bin/python ] || python3 -m venv $v; $v/bin/pip install -q -U pip setuptools wheel >/dev/null 2>&1; $v/bin/pip install -q "$@"; echo "venv $n"; }
link() { for f in $(find $L/pkg -type f -perm -u+x -size +1M ! -name "*.tar.gz" ! -name "*.zip"); do ln -sf $f $HOME/.local/bin/$(basename $f); done; }

# release binaries
gh aquasecurity/trivy 'trivy_.*Linux-64bit\.tar\.gz'
gh projectdiscovery/nuclei 'nuclei_.*linux_amd64\.zip'
gh BishopFox/cloudfox 'cloudfox-linux-amd64\.zip'
gh turbot/steampipe 'steampipe_linux_amd64\.tar\.gz'
gh opentofu/opentofu 'tofu_.*linux_amd64\.zip'
gh caddyserver/caddy 'caddy_.*linux_amd64\.tar\.gz'
gh getsops/sops 'sops-.*linux\.amd64'
gh FiloSottile/age 'age-.*linux-amd64\.tar\.gz'
gh gitleaks/gitleaks 'gitleaks_.*linux_x64\.tar\.gz'
gh trufflesecurity/trufflehog 'trufflehog_.*linux_amd64\.tar\.gz'
gh aquasecurity/kube-bench 'kube-bench_.*linux_amd64\.tar\.gz'
gh rclone/rclone 'rclone-.*linux-amd64\.zip'
gh peak/s5cmd 's5cmd_.*Linux-64bit\.tar\.gz'
gh StackExchange/dnscontrol 'dnscontrol_.*linux_amd64\.tar\.gz'
link
chmod +x $L/dl/sops-* 2>/dev/null; ln -sf $L/dl/sops-* $HOME/.local/bin/sops

# direct downloads
curl -sSL -o $L/dl/awscli.zip https://awscli.amazonaws.com/awscli-exe-linux-x86_64.zip && unzip -q -o $L/dl/awscli.zip -d $L/dl/aws && $L/dl/aws/aws/install -i $L/aws-cli -b $HOME/.local/bin --update
curl -sSL -o $L/dl/cloudflared https://github.com/cloudflare/cloudflared/releases/latest/download/cloudflared-linux-amd64 && chmod +x $L/dl/cloudflared && ln -sf $L/dl/cloudflared $HOME/.local/bin/cloudflared
curl -sSL -o $L/dl/gcloud.tar.gz https://dl.google.com/dl/cloudsdk/channels/rapid/downloads/google-cloud-cli-linux-x86_64.tar.gz && tar xzf $L/dl/gcloud.tar.gz -C $L/pkg && for b in gcloud gsutil bq; do ln -sf $L/pkg/google-cloud-sdk/bin/$b $HOME/.local/bin/$b; done
KV=$(curl -s https://dl.k8s.io/release/stable.txt) && curl -sSL -o $L/dl/kubectl https://dl.k8s.io/release/$KV/bin/linux/amd64/kubectl && chmod +x $L/dl/kubectl && ln -sf $L/dl/kubectl $HOME/.local/bin/kubectl

# python tools, isolated
venv prowler prowler
venv scoutsuite scoutsuite
venv iam cloudsplaining parliament policy-sentry "setuptools<81"
venv checkov checkov
venv principalmapper principalmapper
# principalmapper 1.1.3 still does `from collections import Mapping`, removed in py3.10
for PF in $L/venvs/principalmapper/lib/python3*/site-packages/principalmapper/util/case_insensitive_dict.py; do
  [ -f "$PF" ] && sed -i 's/^from collections import Mapping, MutableMapping, OrderedDict/from collections import OrderedDict\nfrom collections.abc import Mapping, MutableMapping/' "$PF"
done
venv pacu pacu
venv carto cartography
venv roadrecon roadrecon
venv kubehunter kube-hunter
venv s3scanner s3scanner
venv mail checkdmarc dkimpy
for t in prowler scout cloudsplaining parliament pmapper roadrecon kube-hunter s3scanner checkdmarc pacu cartography; do
  for v in $L/venvs/*/bin/$t; do [ -x "$v" ] && ln -sf "$v" $HOME/.local/bin/$t; done
done
echo "done. export PATH=\"\$HOME/.local/bin:\$PATH\""
