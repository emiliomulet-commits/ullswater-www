#!/usr/bin/env bash
O=reports/informe-2026-12-09; D=ullswaterinvestments.com
{
for h in proactedge hoskit samba cognigene ehdsjungle drmbank argos; do echo "##### https://$h.$D/"; curl -sS -m 20 -D - -o /dev/null "https://$h.$D/" | tr -d '\r' | grep -iv 'report-to\|^nel\|cf-ray\|x-timer\|x-served\|x-fastly\|x-github-req'; printf 'HTTP: '; curl -sS -m 20 -o /dev/null -w '%{http_code} -> %{redirect_url}\n' "http://$h.$D/"; done
for h in www tenders api; do echo "##### HTTP detalle http://$h.$D/"; curl -sS -m 20 -D - -o /dev/null "http://$h.$D/" | tr -d '\r' | head -12; done
} > "$O/cabeceras2.txt" 2>&1
{
for h in www calls tenders api news; do echo "## $h"; for v in tls1 tls1_1 tls1_2 tls1_3; do out=$(echo | timeout 10 openssl s_client -$v -servername $h.$D -connect $h.$D:443 2>&1); p=$(echo "$out" | grep -m1 -o 'Protocol *: *[A-Za-z0-9.]*\|New, [A-Za-z0-9.]*, Cipher is [A-Z0-9_-]*'); echo "$v => ${p:-sin handshake} $(echo "$out" | grep -m1 -o 'alert[a-z ]*\|no protocols available\|unsupported protocol')"; done; done
echo "## openssl"; openssl version
} > "$O/tls2.txt" 2>&1
