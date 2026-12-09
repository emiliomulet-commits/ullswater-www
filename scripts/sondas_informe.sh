#!/usr/bin/env bash
# Informe técnico 2026-12-09: cabeceras, DNS, TLS y archivos conocidos (solo lectura).
O=${OUT:-reports/informe-2026-12-09}; mkdir -p "$O"
D=ullswaterinvestments.com
UA="Mozilla/5.0 (compatible; UllswaterInforme/1.0)"
{
for h in www calls tenders news events api dataspaces benchmark; do
  echo "##### https://$h.$D/"; curl -sS -m 30 -A "$UA" -D - -o /dev/null "https://$h.$D/" | tr -d '\r'
  echo "##### HTTP http://$h.$D/"; curl -sS -m 30 -A "$UA" -o /dev/null -w '%{http_code} -> %{redirect_url}\n' "http://$h.$D/"
done
echo "##### apex https://$D/"; curl -sS -m 30 -A "$UA" -D - -o /dev/null "https://$D/" | tr -d '\r'
echo "##### compresion br www"; curl -sS -m 30 -H 'Accept-Encoding: br, gzip' -D - -o /dev/null "https://www.$D/" | tr -d '\r' | grep -i 'content-encoding\|content-length\|cache-control\|age:\|cf-cache'
echo "##### asset www"; a=$(curl -s "https://www.$D/" | grep -o '/assets/[^"]*\.\(css\|js\|woff2\)' | head -3); for x in $a; do echo "== $x"; curl -sS -D - -o /dev/null "https://www.$D$x" | tr -d '\r' | grep -i 'cache-control\|content-type\|age:\|cf-cache\|etag\|last-mod'; done
echo "##### asset calls"; a=$(curl -s "https://calls.$D/" | grep -o '/assets/[^"]*\.\(css\|js\|woff2\)' | head -3); for x in $a; do echo "== $x"; curl -sS -D - -o /dev/null "https://calls.$D$x" | tr -d '\r' | grep -i 'cache-control\|content-type\|age:\|cf-cache\|etag'; done
echo "##### widget"; curl -sS -D - -o /dev/null "https://api.$D/widget.js" | tr -d '\r'
echo "##### widget workers.dev"; curl -sS -o /dev/null -w '%{http_code}\n' "https://ullswater-ai.emilio-mulet-b52.workers.dev/widget.js"
echo "##### CORS api"; curl -sS -X OPTIONS -H 'Origin: https://evil.example' -H 'Access-Control-Request-Method: POST' -D - -o /dev/null "https://api.$D/ask" | tr -d '\r'
for p in /robots.txt /.well-known/security.txt /security.txt /llms.txt /humans.txt /sitemap.xml /sitemap-index.xml /favicon.ico /apple-touch-icon.png /manifest.webmanifest /site.webmanifest /ads.txt /.git/HEAD /.env /wp-login.php; do
  for h in www calls tenders; do printf '%s %s ' "$h" "$p"; curl -sS -m 20 -o /tmp/b -w '%{http_code} %{content_type} %{size_download}\n' "https://$h.$D$p"; done; done
echo "##### robots www"; curl -s "https://www.$D/robots.txt"; echo "##### robots calls"; curl -s "https://calls.$D/robots.txt"; echo "##### robots tenders"; curl -s "https://tenders.$D/robots.txt"
echo "##### llms www (cabeza)"; curl -s "https://www.$D/llms.txt" | head -30
echo "##### metodos"; for m in TRACE PUT DELETE; do printf '%s ' $m; curl -sS -X $m -o /dev/null -w '%{http_code}\n' "https://www.$D/"; done
} > "$O/cabeceras.txt" 2>&1
{
for t in A AAAA MX TXT NS CAA SOA; do echo "## $t $D"; dig +short $t $D; done
echo "## TXT _dmarc"; dig +short TXT _dmarc.$D
for s in selector1._domainkey selector2._domainkey google._domainkey; do echo "## TXT $s"; dig +short TXT $s.$D; done
echo "## DS (DNSSEC)"; dig +short DS $D; echo "## DNSKEY"; dig +short DNSKEY $D | head -2
echo "## MTA-STS"; dig +short TXT _mta-sts.$D; curl -s -m 15 https://mta-sts.$D/.well-known/mta-sts.txt | head -5
echo "## TLSRPT"; dig +short TXT _smtp._tls.$D
echo "## BIMI"; dig +short TXT default._bimi.$D
for h in www calls tenders news events api dataspaces benchmark; do echo "## CNAME $h"; dig +short CNAME $h.$D; dig +short A $h.$D | head -2; done
} > "$O/dns.txt" 2>&1
{
for h in www calls tenders api; do echo "## $h"; for v in tls1 tls1_1 tls1_2 tls1_3; do printf '%s ' $v; echo | timeout 10 openssl s_client -$v -servername $h.$D -connect $h.$D:443 2>/dev/null | grep -q 'Cipher is' && echo acepta || echo rechaza; done
  echo | openssl s_client -servername $h.$D -connect $h.$D:443 2>/dev/null | openssl x509 -noout -issuer -subject -dates -ext subjectAltName 2>/dev/null | head -8
  printf 'HTTP/3 alt-svc: '; curl -sI https://$h.$D/ | grep -i alt-svc | tr -d '\r'; echo; done
} > "$O/tls.txt" 2>&1
echo hecho
