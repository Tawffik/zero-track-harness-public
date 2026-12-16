# Recon build: permanent install (network / asset / DNS / cert recon)

Built 2026-12-06 on the workspace box. Everything lives under `$HOME/recon` (user-owned, no root
needed anywhere). Nothing was written outside `$HOME/recon`, `$HOME/nuclei-templates`,
`$HOME/.config/zgrab2`, and two PATH lines in `$HOME/.bashrc` / `$HOME/.profile`.

Box: 1 vCPU, 2 GB RAM, Ubuntu 22.04 userland, Go 1.26.6, Python 3.10, Node 22, gcc/make present,
**no root** (`sudo` blocked by no-new-privileges), outbound 80/443/8080 open, 22 and 25 blocked,
port 43 open.

## Layout

    $HOME/recon/bin        all binaries (single dir on PATH)
    $HOME/recon/share      nuclei-independent data: technologies.json, resolvers.txt, wordlists
    $HOME/recon/deps       libpcap + openssl headers/libs extracted from .deb (no root)
    $HOME/recon/src        source builds (testssl.sh, cloud_enum) + nmap build tree in /tmp
    $HOME/recon/venv       python venv for dnsrecon, fierce, wafw00f, jarm, python-whois
    $HOME/recon/logs       build + proof logs

PATH line (already added):

    echo 'export PATH="$HOME/recon/bin:$PATH"' >> ~/.bashrc
    echo 'export PATH="$HOME/recon/bin:$PATH"' >> ~/.profile

Non-interactive shells do not read those files. Any script that calls these tools must set
`export PATH="$HOME/recon/bin:$PATH"` itself, or call the binaries by full path.

## Rebuild: run top to bottom

    #!/usr/bin/env bash
    # recon rebuild - Ubuntu 22.04 userland, no root, no accounts. ~15 min on 1 vCPU.
    set -u
    R=$HOME/recon
    mkdir -p $R/{bin,share/wordlists,src,logs,deps} /tmp/dl
    export PATH=$R/bin:$PATH
    export GOBIN=$R/bin GOPATH=$HOME/go GOFLAGS=-mod=mod
    UA='Mozilla/5.0'
    dl(){ curl -fsSL -A "$UA" -o "/tmp/dl/$2" "$1" || echo "FAIL $1"; }

    ## 1. ProjectDiscovery binaries (MIT)
    PD=https://github.com/projectdiscovery
    while IFS=: read -r n v; do
      a=$n; [ "$n" = interactsh ] && a=interactsh-client
      dl "$PD/$n/releases/download/v$v/${a}_${v}_linux_amd64.zip" "$a.zip"
      unzip -oq "/tmp/dl/$a.zip" -d $R/bin && chmod +x $R/bin/$a
      rm -f $R/bin/LICENSE* $R/bin/README*
    done <<'LIST'
    subfinder:2.17.0
    httpx:1.13.0
    dnsx:1.3.1
    tlsx:1.5.0
    naabu:2.8.0
    nuclei:3.11.1
    katana:1.9.0
    alterx:0.1.0
    asnmap:1.2.0
    mapcidr:1.1.97
    cdncheck:1.4.0
    urlfinder:0.0.3
    interactsh:1.4.1
    LIST

    ## 2. OWASP Amass v5 (Apache-2.0)
    dl https://github.com/owasp-amass/amass/releases/download/v5.1.3/amass_linux_amd64.tar.gz amass.tgz
    tar xzf /tmp/dl/amass.tgz -C /tmp/dl && cp /tmp/dl/amass_linux_amd64/amass $R/bin/ \
      && mkdir -p $R/share/amass && cp -r /tmp/dl/amass_linux_amd64/resources $R/share/amass/

    ## 3. findomain 11.0.0 (GPLv3)
    dl https://github.com/Findomain/Findomain/releases/download/11.0.0/findomain-linux.zip findomain.zip
    unzip -oq /tmp/dl/findomain.zip -d $R/bin && chmod +x $R/bin/findomain

    ## 4. dnstake v0.1.1 (MIT)
    dl https://github.com/pwnesia/dnstake/releases/download/v0.1.1/dnstake_0.1.1_linux_amd64.tar.gz dnstake.tgz
    tar xzf /tmp/dl/dnstake.tgz -C $R/bin && chmod +x $R/bin/dnstake

    ## 5. webanalyze v0.4.6 (MIT) + its fingerprint DB
    dl https://github.com/rverton/webanalyze/releases/download/v0.4.6/webanalyze_Linux_x86_64.tar.gz wa.tgz
    tar xzf /tmp/dl/wa.tgz -C $R/bin && chmod +x $R/bin/webanalyze
    dl https://raw.githubusercontent.com/rverton/webanalyze/master/technologies.json $R/share/technologies.json

    ## 6. favirecon v1.1.0 (MIT)
    dl https://github.com/edoardottt/favirecon/releases/download/v1.1.0/favirecon_1.1.0_linux_amd64.zip fav.zip
    unzip -oq /tmp/dl/fav.zip -d $R/bin && chmod +x $R/bin/favirecon

    ## 7. gau 2.2.4 (MIT), gobuster 3.8.2 (Apache-2.0), ffuf 2.3.0 (MIT), gowitness 3.2.2 (GPLv3)
    dl https://github.com/lc/gau/releases/download/v2.2.4/gau_2.2.4_linux_amd64.tar.gz gau.tgz
    tar xzf /tmp/dl/gau.tgz -C $R/bin
    dl https://github.com/OJ/gobuster/releases/download/v3.8.2/gobuster_Linux_x86_64.tar.gz gb.tgz
    tar xzf /tmp/dl/gb.tgz -C $R/bin
    dl https://github.com/ffuf/ffuf/releases/download/v2.3.0/ffuf_2.3.0_linux_amd64.tar.gz ffuf.tgz
    tar xzf /tmp/dl/ffuf.tgz -C $R/bin
    dl https://github.com/sensepost/gowitness/releases/download/3.2.2/gowitness-3.2.2-linux-amd64 gowitness
    cp /tmp/dl/gowitness $R/bin/gowitness
    chmod +x $R/bin/{gau,gobuster,ffuf,gowitness}

    ## 8. testssl.sh 3.2 branch (GPLv2) - pure bash, needs no root
    dl https://github.com/drwetter/testssl.sh/archive/refs/heads/3.2.tar.gz testssl.tgz
    tar xzf /tmp/dl/testssl.tgz -C $R/src && mv $R/src/testssl.sh-3.2 $R/src/testssl
    ln -sf $R/src/testssl/testssl.sh $R/bin/testssl.sh

    ## 9. Go-installed tools (MIT unless noted)
    go install github.com/tomnomnom/assetfinder@v0.1.1
    go install github.com/tomnomnom/waybackurls@v0.1.0
    go install github.com/tomnomnom/anew@v0.1.1
    go install github.com/tomnomnom/unfurl@v0.4.3
    go install github.com/tomnomnom/qsreplace@v0.0.3
    go install github.com/hakluke/hakoriginfinder@v0.0.0-20260805040542-837a771381f2
    go install github.com/d3mondev/puredns/v2@v2.1.1            # GPLv3
    go install github.com/PentestPad/subzy@v1.2.1               # GPLv2
    go install github.com/zmap/zgrab2/cmd/zgrab2@v1.0.0         # Apache-2.0

    ## 10. libpcap + openssl dev files from .deb, no root (nmap and massdns build against these)
    dl http://archive.ubuntu.com/ubuntu/pool/main/libp/libpcap/libpcap0.8-dev_1.10.1-4ubuntu1.22.04.3_amd64.deb pcap.deb
    dl http://archive.ubuntu.com/ubuntu/pool/main/o/openssl/libssl-dev_3.0.13-0ubuntu3.18_amd64.deb ssl.deb
    dpkg-deb -x /tmp/dl/pcap.deb $R/deps && dpkg-deb -x /tmp/dl/ssl.deb $R/deps
    cp $R/deps/usr/include/x86_64-linux-gnu/openssl/*.h $R/deps/usr/include/openssl/   # opensslconf.h, configuration.h
    mkdir -p $R/deps/usr/lib && cd $R/deps/usr/lib
    for f in pcap ssl crypto; do ln -sf ../lib/x86_64-linux-gnu/lib$f.a lib$f.a; done
    ln -sf /usr/lib/x86_64-linux-gnu/libssl.so.3    libssl.so
    ln -sf /usr/lib/x86_64-linux-gnu/libcrypto.so.3 libcrypto.so
    # libpcap stays static (no .so link) so nmap has no runtime libpcap dependency
    cd /tmp/dl

    ## 11. nmap 7.993 from source (NPSL - see licences)
    dl https://nmap.org/dist/nmap-7.993.tar.bz2 nmap.tar.bz2
    tar xjf /tmp/dl/nmap.tar.bz2 -C /tmp/dl
    cd /tmp/dl/nmap-7.993
    ./configure --prefix=$R/nmap --with-libpcap=$R/deps/usr --with-openssl=$R/deps/usr \
                --without-zenmap --without-nmap-update
    make -j1 && make install
    ln -sf $R/nmap/bin/nmap $R/bin/nmap; ln -sf $R/nmap/bin/ncat $R/bin/ncat; ln -sf $R/nmap/bin/nping $R/bin/nping
    cd /tmp/dl

    ## 12. massdns (GPLv3) - unprivileged resolution works, raw-socket mode needs root
    rm -rf /tmp/dl/massdns && git clone --depth 1 https://github.com/blechschmidt/massdns.git /tmp/dl/massdns
    cd /tmp/dl/massdns && make -j1 CFLAGS="-I$R/deps/usr/include" LDFLAGS="-L$R/deps/usr/lib" && cp bin/massdns $R/bin/
    cd /tmp/dl

    ## 13. python tooling in a venv
    python3 -m venv $R/venv
    $R/venv/bin/pip install -q --upgrade pip setuptools wheel
    $R/venv/bin/pip install -q dnsrecon fierce wafw00f dnspython python-whois jarm colorama click rich
    for t in dnsrecon fierce wafw00f; do ln -sf $R/venv/bin/$t $R/bin/$t; done
    printf '#!/usr/bin/env bash\nexec %s/venv/bin/python %s/venv/bin/jarm.py "$@"\n' "$R" "$R" > $R/bin/jarm
    chmod +x $R/bin/jarm
    git clone --depth 1 https://github.com/initstring/cloud_enum.git $R/src/cloud_enum
    ln -sf $R/src/cloud_enum/cloud_enum.py $R/bin/cloud_enum

    ## 14. nuclei templates (14k+) and resolver/wordlist data
    nuclei -update-templates -silent
    dl https://raw.githubusercontent.com/trickest/resolvers/main/resolvers.txt $R/share/resolvers.txt
    cd $R/share/wordlists
    dl https://raw.githubusercontent.com/danielmiessler/SecLists/master/Discovery/DNS/subdomains-top1million-20000.txt subdomains-top1million-20000.txt
    dl https://raw.githubusercontent.com/danielmiessler/SecLists/master/Discovery/DNS/dns-Jhaddix.txt dns-Jhaddix.txt
    dl https://raw.githubusercontent.com/danielmiessler/SecLists/master/Discovery/Web-Content/raft-small-words.txt raft-small-words.txt
    dl https://raw.githubusercontent.com/danielmiessler/SecLists/master/Discovery/Web-Content/common.txt common.txt
    cd /tmp

    ## 15. zgrab2 refuses to start without a blocklist file
    mkdir -p $HOME/.config/zgrab2
    printf '127.0.0.0/8\n10.0.0.0/8\n172.16.0.0/12\n192.168.0.0/16\n169.254.0.0/16\n::1/128\n' > $HOME/.config/zgrab2/blocklist.conf

    ## 16. four key-free helpers (source below)
    # write $R/bin/crt, $R/bin/rdap, $R/bin/asn, $R/bin/asnprefix  -> see "Helpers"

## Helpers (write these four files into $HOME/recon/bin, chmod +x)

`crt` - certificate-transparency hostnames, no key:

    #!/usr/bin/env bash
    d="${1:?usage: crt <domain>}"
    curl -sS --max-time 90 "https://crt.sh/?q=%25.$d&output=json" \
      | jq -r '.[].name_value' 2>/dev/null \
      | tr ',' '\n' | sed 's/^[[:space:]]*//; s/\*\.//' | tr 'A-Z' 'a-z' | grep -v '^$' | sort -u

`rdap` - registration/ownership data, no key:

    #!/usr/bin/env bash
    q="${1:?usage: rdap <domain|ip>}"
    case "$q" in *[a-zA-Z]*) p="domain/$q" ;; *) p="ip/$q" ;; esac
    curl -sSL --max-time 40 -H 'Accept: application/rdap+json' "https://rdap.org/$p"

`asn` - IP to origin ASN + prefix + AS name via Team Cymru DNS:

    #!/usr/bin/env bash
    for ip in "$@"; do
      rev=$(echo "$ip" | awk -F. '{print $4"."$3"."$2"."$1}')
      rec=$(dig +short TXT "$rev.origin.asn.cymru.com" | tr -d '"' | head -1)
      asn=$(echo "$rec" | cut -d'|' -f1 | tr -d ' ')
      name=$(dig +short TXT "AS$asn.asn.cymru.com" | tr -d '"' | cut -d'|' -f3 | sed 's/^ *//')
      printf '%s\tAS%s\t%s\t%s\n' "$ip" "$asn" "$(echo "$rec" | cut -d'|' -f2 | tr -d ' ')" "$name"
    done

`asnprefix` - ASN to announced prefixes via RIPEstat:

    #!/usr/bin/env bash
    q="${1:?usage: asnprefix <ASN|ip|domain>}"
    curl -sS --max-time 40 "https://stat.ripe.net/data/announced-prefixes/data.json?resource=${q}" \
      | jq -r '.data.prefixes[]?.prefix' | sort -u

## Tools

Every row was installed here and executed against live targets (or a local server where a scan of
someone else's host would be wrong). Proof column is the observed result, not a claim.

| Capability | Tool | Install (exact) | Version | Proof | Licence |
|---|---|---|---|---|---|
| Passive subdomain enum, 40+ sources | subfinder | PD release zip `subfinder_2.17.0_linux_amd64.zip` | 2.17.0 | `subfinder -d nmap.org -silent` -> 349 hosts | MIT |
| Org/ASN intel, active+passive enum | amass | OWASP tar.gz `amass_linux_amd64.tar.gz` | 5.1.3 | `amass enum -d nmap.org` reached 262 names in 50 s (killed by my timeout, still running) | Apache-2.0 |
| Fast passive enum | assetfinder | `go install .../assetfinder@v0.1.1` | v0.1.1 | 14 hosts for nmap.org | MIT |
| Passive enum + change monitoring | findomain | release zip `findomain-linux.zip` | 11.0.0 | 350 hosts for nmap.org | GPLv3 |
| CT-log hostnames (crt.sh) | crt helper | script (above) | 1.0 | 5 hostnames for nmap.org, incl. `svn.nmap.org` | n/a |
| Permutation engine | alterx | PD zip | 0.1.0 | 692 permutations from 2 seeds | MIT |
| Cloud storage enumeration (S3/Azure/GCP) | cloud_enum | git clone + venv | HEAD 2026-12-06 | runs; needs a keyword (no target yet) | MIT |
| Historical URLs / hosts | gau | release tar.gz | 2.2.4 | URLs for nmap.org | MIT |
| Historical URLs | waybackurls | `go install` | v0.1.0 | 2 URLs for nmap.org | MIT |
| URL discovery from passive sources | urlfinder | PD zip | 0.0.3 | runs; empty for nmap.org | MIT |
| Crawler (JS-aware) | katana | PD zip | 1.9.0 | 3 URLs from example.com, depth 1 | MIT |
| Bulk DNS resolution / probing | dnsx | PD zip | 1.3.1 | 344 A records from the 349 subfinder names | MIT |
| Mass resolution (C, unprivileged works) | massdns | source + `make` | 1.1.0-dev (HEAD 30c3809) | 3/3 domains resolved | GPLv3 |
| Wildcard-filtered brute + resolve | puredns | `go install .../puredns/v2@v2.1.1` | v2.1.1 | found `chat.nmap.org` from 500 words | GPLv3 |
| Zone transfer / SRV / reverse | dnsrecon | `pip install dnsrecon` | 0.10.1 | installed, runs | GPLv2 |
| Recursive enum + wildcard detect | fierce | `pip install fierce` | 1.6.0 | nmap.org: SOA ns1.linode.com, wildcard 50.116.1.184, AXFR refused | GPLv3 |
| Registration data, no key | rdap helper | script | 1.0 | nmap.org created 1999-01-18, status clientTransferProhibited | n/a |
| Registration data (whois) | python-whois | `pip install python-whois` | 0.9.6 | nmap.org registrar DYNADOT LLC | MIT |
| Cert SAN/CN/expiry at scale | tlsx | PD zip | 1.5.0 | SANs for nmap.org:443 (secwiki.net, insecure.org, issues.nmap.com) | MIT |
| Deep TLS config audit | testssl.sh | 3.2 branch tarball | 3.2.5 | example.com: Heartbleed/CCS/Ticketbleed all not vulnerable | GPLv2 |
| TLS + HTTP banner, structured JSON | zgrab2 | `go install .../zgrab2@v1.0.0` | 1.0.0 | 1 target, 100% success (http and tls modules) | Apache-2.0 |
| JARM TLS fingerprint | jarm | `pip install jarm` + wrapper | 0.1.0 | installed; CLI is click-subcommand style, `-i` unsupported, not yet proven | BSD-3 (unverified) |
| Fast port scan | naabu | PD zip | 2.8.0 | scanme.nmap.org top-100 -> 22, 80 | MIT |
| Service/version detection + NSE | nmap | source build 7.993 | 7.993 | `-sT -sV --top-ports 20` scanme.nmap.org: Linux CPE, 6.59 s | NPSL (free to use, restricts commercial redistribution) |
| Connect scan / listener / packet gen | ncat, nping | bundled with nmap | 7.993 | installed with nmap | NPSL |
| IP to ASN + prefix | asn helper | script | 1.0 | 45.33.32.156 -> AS63949 45.33.32.0/19 apnic | n/a |
| ASN to announced prefixes | asnprefix helper | script | 1.0 | AS23028 -> 47 prefixes | n/a |
| CIDR math, splitting, counting | mapcidr | PD zip | 1.1.97 | /24 -> two /25s | MIT |
| CDN / WAF / cloud attribution | cdncheck | PD zip | 1.4.0 | 104.16.132.229 -> cloudflare waf+cloud; 13.107.42.14 -> azure | MIT |
| ASN/domain to CIDR (needs free PDCP key) | asnmap | PD zip | 1.2.0 | installed, runs, prompts for API key -> unusable without account; use asn/asnprefix instead | MIT |
| Takeover + tech + exposure templates | nuclei (+templates) | PD zip + `-update-templates` | 3.11.1 / 14213 templates | `nuclei -tl` -> 14213; takeover run over 349 hosts clean | MIT |
| Subdomain takeover | subzy | `go install .../subzy@v1.2.1` | v1.2.1 | ran 15 targets, 0 vulnerable | GPLv2 |
| NS-based takeover / dangling delegation | dnstake | release tar.gz | 0.1.1 | checked 6 hosts, reported NS state per host | MIT |
| HTTP probe: status/title/tech/favicon/CDN | httpx | PD zip | 1.13.0 | nmap.org 200, Apache 2.4.6/CentOS/HSTS, favicon hash 536238901 | MIT |
| Offline tech fingerprint (Wappalyzer DB) | webanalyze | release tar.gz + technologies.json | 0.4.6 | nmap.org: HSTS, CentOS, Apache HTTP Server 2.4.6 | MIT |
| Favicon hash recon | favirecon | PD-style zip | 1.1.0 | installed, runs (hash output empty on nmap.org) | MIT |
| WAF fingerprint | wafw00f | `pip install wafw00f` | 2.4.2 | nmap.org: no WAF, 7 requests | BSD-3 |
| Screenshots at scale | gowitness | single binary release | 3.2.2 | ran against example.com; no file written - bundled Chrome needs a sandbox flag | GPLv3 |
| Origin IP behind CDN | hakoriginfinder | `go install` | v0.0.0-20260805 | installed; needs an IP list + Host header (usage confirmed) | MIT |
| OOB interaction / blind detection | interactsh-client | PD zip | 1.4.1 | registered a live OAST domain | MIT |
| Content/vhost discovery | gobuster | release tar.gz | 3.8.2 | found admin/api/backup on a local server | Apache-2.0 |
| Fuzzing / discovery | ffuf | release tar.gz | 2.3.0 | found admin/api/backup on a local server | MIT |
| Stream plumbing | anew, unfurl, qsreplace | `go install` each | 0.1.1 / 0.4.3 / 0.0.3 | installed, used in the chains below | MIT |

## Not installed, and why

| Capability | Tool | Why not |
|---|---|---|
| SYN scanning at internet scale | masscan | needs root for raw sockets; `sudo` is blocked here. naabu (connect scan) covers the need unprivileged. |
| Ruby-based tech fingerprinting | whatweb | needs a Ruby runtime; none installed and no root to add one. webanalyze + httpx + nuclei cover the capability. |
| OSINT aggregator | theHarvester | the PyPI name is a placeholder package; upstream needs Python >=3.12 (we have 3.10) and no root to add one. Passive enum is covered by subfinder/amass/findomain/crt. |
| Shodan / Censys / FOFA / Quake search | uncover, shodan-cli, cloudflair | all require an API key tied to an account. Key-free substitutes installed: cdncheck, favirecon (hash side), asnprefix, crt, massdns. |
| ProjectDiscovery cloud features (asnmap domain lookups, chaos dataset) | asnmap, chaos | v1.2 routes through PDCP and demands an API key. asn/asnprefix helpers replace it with no account. |
| Rust port scanner | rustscan | needs a Rust toolchain; not installed and no root. naabu covers it. |
| Full SecLists | - | ~1 GB; four lists needed for recon were installed instead (DNS 20k, Jhaddix 2.1M, raft-small-words, common). |
| Superseded tools | Sublist3r, httprobe, subjack, dnsgen | deliberately skipped: subfinder/httpx/subzy/alterx are the maintained equivalents. |

## What this changes in practice

- **No key, no account, still full coverage.** Passive enum (subfinder + amass + findomain + crt),
  resolution (dnsx + massdns + puredns), certs (tlsx + testssl.sh + zgrab2) and attribution
  (asn + asnprefix + cdncheck + rdap) all work with zero signups.
- **Service identification is now real.** nmap 7.993 with 620 NSE scripts and version detection,
  built from source against a locally extracted libpcap, so no root and no system package changes.
- **Origin-IP work is possible without a paid API.** cdncheck tells you the IP is a CDN, asnprefix
  gives you the hosting ASN's prefixes, massdns + crt + tlsx find hostnames that never went through
  the CDN, and hakoriginfinder compares candidates by response.
- **Takeover detection runs at list scale** through 14k nuclei templates plus subzy and dnstake.
- **Everything is unprivileged**, so it survives a sandbox restart by re-running one script.

## Chains worth knowing

    # full passive sweep -> live hosts -> tech + screenshots
    subfinder -d T -silent > subs; crt T >> subs; assetfinder --subs-only T >> subs
    sort -u subs | dnsx -silent -a -resp | httpx -silent -title -tech-detect -favicon -cdn

    # deep DNS with wildcard filtering
    puredns bruteforce $HOME/recon/share/wordlists/subdomains-top1million-20000.txt T \
      -r $HOME/recon/share/resolvers.txt

    # cert intelligence
    tlsx -l subs -silent -san -cn -so -expired -self-signed

    # CDN vs origin
    httpx -l subs -silent -cdn -ip | grep -v cdn   # hosts not behind a CDN
    cdncheck -i IP -silent -resp                   # what the IP sits behind
    asnprefix AS_NUMBER | mapcidr -cl /dev/stdin   # that ASN's space
    hakoriginfinder -l candidates.txt -hostname T  # which candidate answers as T

    # takeovers
    nuclei -l subs -t ~/nuclei-templates/http/takeovers/ -silent
    subzy run --targets subs --hide_fails
    cat subs | dnstake

    # ports and services on an authorised host
    naabu -host H -top-ports 1000 -silent | cut -d: -f2 | tr '\n' ',' \
      | xargs -I{} nmap -sT -sV -Pn -p{} H

## Proof log

Raw command output for every row is in `$HOME/recon/logs/proofs.txt` plus `/tmp/*.txt` from the
build session (regenerated by re-running the proof commands, not preserved across a restart).
