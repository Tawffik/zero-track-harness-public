#!/bin/bash
cd /downloads/mcp
curl -sS "https://api.github.com/search/repositories?q=mcp+in:name+created:%3E2026-09-01&sort=stars&order=desc&per_page=30" -o newmcp.json
jq -r '.items[] | "\(.stargazers_count)\t\(.full_name)"' newmcp.json | head -30
echo "=================== scan ==================="
jq -r '.items[] | select(.stargazers_count>=300) | .full_name' newmcp.json | head -14 > cand.txt
while read -r r; do
  n=$(echo "$r" | tr '/' '_')
  [ -d "$n" ] || timeout 60 git clone -q --depth 1 "https://github.com/$r.git" "$n" 2>/dev/null
  [ -d "$n" ] || { echo "SKIP $r"; continue; }
  sec="no"
  [ -f "$n/SECURITY.md" ] && sec="YES"
  [ -f "$n/.github/SECURITY.md" ] && sec="YES"
  http=$(grep -rls --include=*.ts --include=*.js --include=*.py --include=*.go -E "express\(|fastify|createServer|StreamableHTTPServerTransport|/sse|streamable" "$n" 2>/dev/null | grep -v node_modules | grep -v test | wc -l)
  echo "$r  security_md=$sec  http_files=$http"
done < cand.txt
