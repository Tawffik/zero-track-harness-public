#!/usr/bin/env python3
"""Emit one EXCLUSIONS.md per programme folder from the register data below.

The data is the transcription of what each programme publishes, read 2026-12-06.
Nothing here is inferred: a programme whose page could not be read is recorded as
unreadable with the failure, not as "no exclusions".

Run: python3 build_registers.py <repo-root>
"""

import os
import sys

READ = "2026-12-06"

# slug: (platform, url, status, clauses[(id, quote, kills)], bars[(id, quote)], note)
R = {}

R["superdrug"] = ("Intigriti", "https://app.intigriti.com/programs/aswatson/superdrug/detail", "ok", [
    ("SD-EX-01", "Brute force on Login, E-giftCards, Promo codes, Vouchers, user account registration", "brute_force, giftcard_enumeration"),
    ("SD-EX-02", "Bypassing rate-limits or the non-existence of rate-limits.", "rate_limit_absence"),
    ("SD-EX-03", "Username/email enumeration", "username_enumeration"),
    ("SD-EX-04", "Verbose messages/files/directory listings without disclosing any sensitive information", "verbose_listing, config_disclosure"),
    ("SD-EX-05", "API key leakage used for insensitive activities/actions", "api_key_leak"),
    ("SD-EX-06", "Disclosed/misconfigured Google Maps API keys", "maps_key"),
    ("SD-EX-07", "Sensitive data in URLs/request bodies when protected by TLS", "url_sensitive_data"),
    ("SD-EX-08", "Tokens leaked to third parties", "token_to_third_party"),
    ("SD-EX-09", "Theoretical security issues with no realistic exploit scenario(s) or attack surfaces, or issues that would require complex end user interactions", "theoretical_no_exploit"),
    ("SD-EX-10", "CORS misconfiguration on non-sensitive endpoints", "cors_nonsensitive"),
    ("SD-EX-11", "Missing cookie flags", "cookie_flags"),
    ("SD-EX-12", "Missing security headers", "security_headers"),
    ("SD-EX-13", "CSRF for non-sensitive actions", "csrf"),
    ("SD-EX-14", "Clickjacking without proven impact", "clickjacking"),
    ("SD-EX-15", "Banner grabbing/Version disclosure", "banner_grab, version_disclosure"),
    ("SD-EX-16", "Sessions not being invalidated", "session_not_invalidated"),
    ("SD-EX-17", "Presence of autocomplete attribute", "autocomplete"),
    ("SD-EX-18", "Subdomain takeover without taking over the subdomain", "subdomain_takeover_unproven"),
    ("SD-EX-19", "Blind SSRF without proven business impact (pingbacks are not sufficient)", "blind_ssrf"),
    ("SD-EX-20", "Host header injection without proven business impact", "host_header_unproven"),
    ("SD-EX-21", "HTTP Request smuggling without any proven impact", "smuggling_unproven"),
    ("SD-EX-22", "Reports that state that software is out of date/vulnerable without a proof-of-concept", "version_disclosure"),
], [
    ("SD-BAR-01", "Mass customer data exposure: emails, addresses, phone numbers, order history, etc."),
    ("SD-BAR-02", "Zero-click mass customer account takeover"),
], "Pulled from the live page and a mirror dated 12 Nov 2026; the clause text is held in `POLICY.md` section 3, which this register transcribes.")

R["aiven"] = ("Bugcrowd", "https://bugcrowd.com/engagements/aiven-mbb-og", "ok", [
    ("AV-EX-01", "In general, services hosted for Aiven by third parties are out of scope. Aiven's test environment is also out of scope.", "third_party_service"),
    ("AV-EX-02", "We will not accept issues that have been previously reported to Aiven through other channels, regardless if whether they have not yet been reported within the Bugcrowd platform.", "duplicate"),
    ("AV-EX-03", "Please do not report cookie or header related issues or other \"best practice\" items unless you can demonstrate unauthorized access.", "cookie_flags, security_headers, hardening_gap"),
    ("AV-EX-04", "If a repository is forked from another repository, and the vulnerability is also present in the repository it's forked from, it is not eligible for a bounty", "dependency_vuln"),
    ("AV-EX-05", "We limit the total payout for reports that show only that Aiven exposes a vulnerability in a third-party dependency.", "dependency_vuln"),
    ("AV-EX-06", "If your vulnerability report is based on the version of running software, please attempt a proof of concept on an Aiven system first.", "version_disclosure"),
    ("AV-EX-07", "Any domain/property of Aiven not listed in the targets section is out of scope. This includes any/all subdomains not listed above.", "out_of_scope_host"),
    ("AV-EX-08", "Please do not submit the server's public key or your own machine's SSH private key.", "info_disclosure"),
], [], "Asset-based list: 13 named out-of-scope targets (aquarium, uptime, video, community, contact, *.aiven.fi, *.avns.net, events, ideas, zendesk, support, Aiven-Labs, support tickets) plus customer services we did not create. No class-based SSRF clause is published.")

R["mattermost"] = ("Bugcrowd", "https://bugcrowd.com/engagements/mattermost-mbb-public", "ok", [
    ("MM-EX-01", "Any domain/property of Mattermost not listed in the targets section is out of scope. This includes any/all subdomains not listed above.", "out_of_scope_host"),
], [], "Seven named out-of-scope assets (about, integrations, docs, academy, developers, the main website). **No class-based exclusion list is published.** This is the register's largest hole: our four Mattermost reports sit in a class the programme has not excluded in writing, so the gate cannot protect us there and says PASS.")

R["wordpress-plugins"] = ("Wordfence", "https://www.wordfence.com/threat-intel/bug-bounty-program/", "ok", [
    ("WF-EX-01", "Anything listed in our 'Common False Positive Reports' is automatically considered Out of Scope", "theoretical_no_exploit"),
    ("WF-EX-02", "Business Logic Flaws where the demonstrated impact is primarily business-related rather than security-related", "business_revenue_logic"),
    ("WF-EX-03", "Vulnerabilities that depend on an external service, provider, or externally-supplied payload, or that can only be demonstrated with a mock harness", "theoretical_no_exploit"),
    ("WF-EX-04", "Vulnerabilities in temporary or one-time-use scripts, such as migration, backup, installation, or restore routines", "theoretical_no_exploit"),
    ("WF-EX-05", "All DoS Vulnerabilities", "dos"),
    ("WF-EX-06", "Limited File Uploads", "file_upload_limited"),
    ("WF-EX-07", "Reflected Cross-Site Scripting", "reflected_xss, xss"),
    ("WF-EX-08", "Arbitrary Shortcode Execution", "shortcode_execution"),
    ("WF-EX-09", "Cross-Site Request Forgery", "csrf"),
    ("WF-EX-10", "Missing Authorization", "authorization"),
    ("WF-EX-11", "Insecure Direct Object Reference", "idor, authorization"),
    ("WF-EX-12", "Basic Information Exposure", "info_disclosure"),
    ("WF-EX-13", "PHP Object Injection w/o a Gadget", "php_object_injection"),
    ("WF-EX-14", "Software containing vulnerable packages or dependencies that are not verifiably exploitable in that plugin or theme", "dependency_vuln"),
    ("WF-EX-15", "Any Vulnerability requiring PR:H to Exploit. Administrator, Editor, and Shop Manager roles, along with any other role that has the unfiltered_html capability fall into this category.", "privilege_high"),
    ("WF-EX-16", "Any Vulnerability requiring mid-level authentication to exploit. This includes Contributor and Author roles, along with any other role that needs to be granted by an administrator", "privilege_mid"),
    ("WF-EX-17", "Open Redirect", "open_redirect"),
    ("WF-EX-18", "Server-Side Request Forgery", "ssrf, blind_ssrf"),
    ("WF-EX-19", "Vulnerabilities dependent on successfully exploiting a race condition that is not easily replicable in a common configuration", "race_condition"),
    ("WF-EX-20", "Cache Poisoning, where this is not a considerable and demonstrable impact to site's security", "cache_poisoning"),
    ("WF-EX-21", "API Key Updates/Overwrites/Reads", "api_key_leak"),
    ("WF-EX-22", "Vulnerabilities that require an administrator to grant a lower-privileged user access they do not have by default", "privilege_grant"),
    ("WF-EX-23", "Vulnerabilities that require excessive brute force to exploit.", "brute_force"),
    ("WF-EX-24", "Private/Hidden/Draft/Pending/Password Protected Post Access", "private_content_access"),
    ("WF-EX-25", "Issues that lead to username enumeration", "username_enumeration"),
    ("WF-EX-26", "Lack of HTTP security headers", "security_headers"),
    ("WF-EX-27", "Clickjacking", "clickjacking"),
    ("WF-EX-28", "Full path disclosure", "path_disclosure"),
    ("WF-EX-29", "Google Maps API key access", "maps_key"),
    ("WF-EX-30", "Endpoints without brute-force or rate limiting protections", "rate_limit_absence"),
    ("WF-EX-31", "Any vulnerability with a CVSS 3.1 score lower than 4.0 that cannot be leveraged to achieve a higher impact", "below_floor"),
], [
    ("WF-BAR-01", "Premium plugins and themes are excluded from scope below 1,000 active installations."),
], "The most consequential register in the estate: it excludes Missing Authorization and IDOR by name, and it throttles a New Researcher who files 10 out-of-scope reports in 7 days.")

R["gitlab"] = ("HackerOne", "https://hackerone.com/gitlab", "ok", [
    ("GL-EX-01", "Automated scanning reports of any kind", "automated_scan"),
    ("GL-EX-02", "GitLab sites of third party software and services", "third_party_service"),
    ("GL-EX-03", "User content on GitLab.com (for example, a user that is not using proper permissions on their projects containing sensitive information)", "misconfigured_user_content"),
    ("GL-EX-04", "Access tokens that do not provide access to GitLab company projects/groups/infrastructure or GitLab team member accounts", "api_key_leak"),
    ("GL-EX-05", "Our customers' GitLab installs", "out_of_scope_host"),
    ("GL-EX-06", "Intentionally public information and hosts", "info_disclosure"),
    ("GL-EX-07", "Social engineering, phishing, or other fraud including but not limited to: internationalized domain name (IDN) homograph attacks, Right-to-left (RTL) Ambiguity, RTL Override (RTLO), SPF and DKIM issues, most HTML content injection, Tabnabbing", "social_engineering, email_spoofing"),
    ("GL-EX-08", "HTML or text injection is eligible only when significant impact can be achieved with minimal user interaction", "xss"),
    ("GL-EX-09", "Missing Security Headers (eg. HSTS, CSP) and Missing Secure Flags on Cookies", "security_headers, cookie_flags"),
    ("GL-EX-10", "TLS/SSL or SSH issues (weak ciphers/key-size/BEAST/CRIME)", "hardening_gap"),
    ("GL-EX-11", "CSRF without any security impact", "csrf"),
    ("GL-EX-12", "User and project enumeration/path disclosure unless an additional impact can be demonstrated", "username_enumeration, path_disclosure"),
    ("GL-EX-13", "Reports where an attacker can validate a guess will not be accepted.", "oracle_guess"),
    ("GL-EX-14", "Reports where an attacker can only disclose the ID of a private element will not be accepted", "info_disclosure"),
    ("GL-EX-15", "Denial of Service (DoS) issues", "dos"),
    ("GL-EX-16", "Lack of, or insufficient, rate limiting.", "rate_limit_absence"),
    ("GL-EX-17", "Reports about CVEs published on mailing lists, groups etc. without demonstrating an impact on GitLab", "version_disclosure"),
    ("GL-EX-18", "GitLab Runner reports that do not demonstrate the ability to impact data of other projects or GitLab infrastructure", "theoretical_no_exploit"),
    ("GL-EX-19", "Clickjacking on pages with no sensitive actions", "clickjacking"),
    ("GL-EX-20", "Open redirects - in general these type of issues are informational", "open_redirect"),
    ("GL-EX-21", "Attacks that require having a victim share or leak a privileged access token", "token_to_third_party"),
    ("GL-EX-22", "Attacks requiring physical access to the victim's computer", "physical"),
    ("GL-EX-23", "Man-in-the-middle attacks", "mitm"),
    ("GL-EX-24", "Metadata disclosure, enumeration, and information gathering issues are out of scope unless the researcher demonstrates a privacy breach that exposes confidential user data or credentials.", "info_disclosure, verbose_listing"),
    ("GL-EX-25", "Bypassing or creating fake licenses, or bypasses of feature restrictions where there is no security impact", "license_bypass"),
    ("GL-EX-26", "Vulnerabilities in Debian packages in the Package Registry", "dependency_vuln"),
    ("GL-EX-27", "For AI hallucination reports, such as AI suggesting a package that does not exist, we will not be accepting any such report going forward.", "ai_generated_report"),
], [], "Also publishes a running table of known prompt-injection instances that are out of scope by name.")

R["vercel"] = ("HackerOne", "https://hackerone.com/vercel", "ok", [
    ("VC-EX-01", "Third-party customer applications and deployments hosted on Vercel", "third_party_service"),
    ("VC-EX-02", "Third-party services, even where reachable under an in-scope domain", "third_party_service"),
    ("VC-EX-03", "Templates, examples, starter projects, and documentation code snippets", "demo_code"),
    ("VC-EX-04", "Third-party dependencies, unless misused by Vercel", "dependency_vuln"),
    ("VC-EX-05", "End of Life (EoL) or deprecated products and features", "version_disclosure"),
    ("VC-EX-06", "Community infrastructure (Discord, GitHub Discussions, etc.)", "out_of_scope_host"),
    ("VC-EX-07", "Issues requiring destructive testing", "destructive_testing"),
    ("VC-EX-08", "Denial of service, including via excessive legitimate use.", "dos"),
    ("VC-EX-09", "Cosmetic issues, UI/UX inconsistencies, or display problems", "cosmetic"),
    ("VC-EX-10", "Attacks requiring MITM", "mitm"),
    ("VC-EX-11", "Cross-Site Request Forgery (CSRF) on unauthenticated forms", "csrf"),
    ("VC-EX-12", "Vulnerabilities only affecting users of outdated or unpatched browsers", "outdated_browser"),
    ("VC-EX-13", "Metric manipulation (activity counts, statistics) without financial or data access impact", "metric_manipulation"),
    ("VC-EX-14", "Username or profile validation issues that do not enable impersonation or a security bypass", "username_enumeration"),
    ("VC-EX-15", "Logical issues with no demonstrated security or significant financial impact", "theoretical_no_exploit"),
    ("VC-EX-16", "Attacks with pre-privileged attackers", "pre_privileged"),
    ("VC-EX-17", "Hardening/Defense In Depth/\"Insufficient Fix\" Issues, unless for critical vulns like RCE", "hardening_gap"),
    ("VC-EX-18", "Build-time tooling (webpack, babel, terser)", "build_tooling"),
    ("VC-EX-19", "Issues in provider packages that are not in the core SDK", "provider_package"),
    ("VC-EX-20", "Do not submit AI generated reports without first reviewing and confirming real impact", "ai_generated_report"),
    ("VC-EX-21", "Already-public Firecracker or other software component CVEs reported as a version match.", "version_disclosure"),
    ("VC-EX-22", "Denial of service against your own sandbox", "sandbox_dos"),
    ("VC-EX-23", "Container namespace escapes that only reach the Firecracker guest OS", "namespace_escape"),
], [], "Also: `@vercel/sandbox` SDK and CLI client code are out of scope; the server-side control plane API is in scope.")

R["mcp-use"] = ("GHSA", "https://github.com/mcp-use/mcp-use/security/policy", "ok", [], [], "The project publishes a reporting route and a response timeline and **no exclusion list at all**. Absence recorded 2026-12-06. A register with no clauses is a fact: the gate can refuse nothing here, and the only protection is the duplicate check and the impact standard.")

R["shopify"] = ("HackerOne", "https://hackerone.com/shopify", "partial", [
    ("SH-EX-01", "The scope of the bug bounty program is limited to the assets listed on the scope page for this program. Valid vulnerabilities on any asset not explicitly listed in scope may be accepted but are ineligible for a reward.", "out_of_scope_host"),
], [], "The ineligible-issues list lives on the scope page, which this fetch did not return. Partial read: one clause, and the ineligible list is recorded as not read rather than as empty.")

R["okx"] = ("HackerOne", "https://hackerone.com/okg", "ok", [
    ("OK-EX-01", "Reports from automated tools or scanners", "automated_scan"),
    ("OK-EX-02", "False positive SQL Injection without a working PoC demonstrating DB/user name extraction", "sqli"),
    ("OK-EX-03", "Spam vulnerabilities, mail spoofing, mail bomb, etc.", "email_spoofing"),
    ("OK-EX-04", "Self-XSS", "self_xss"),
], [], "Also declines to commit to platform standards on IDOR severity for unpredictable IDs, self-sign-up flows, and PII leakage. Those are severity deviations, not exclusions, and are recorded as such.")

R["temu"] = ("HackerOne", "https://hackerone.com/temu", "partial", [
    ("TM-EX-01", "CRLF", "crlf"),
    ("TM-EX-02", "Self-XSS", "self_xss"),
], [], "The out-of-scope list was read only to its second entry before the fetch output was truncated. Partial read: two clauses recorded, the remainder recorded as not read.")

R["tiktok"] = ("HackerOne", "https://hackerone.com/tiktok", "ok", [
    ("TT-EX-01", "Exclusion of academy-outbound-ads.tiktok.com: all reports submitted after 30 Nov 2026, 11:59pm (GMT+8) will be excluded from the scope until further notice.", "out_of_scope_host"),
    ("TT-EX-02", "All reports submitted on https://developers.tiktok.com/minis/ from 23 Feb 2026 are excluded from the scope until further notice", "out_of_scope_host"),
    ("TT-EX-03", "All reports submitted after 13 May 2026, 11:59pm (GMT+8 on any region of TikTok FBT platform will be temporarily excluded.", "out_of_scope_host"),
    ("TT-EX-04", "Exclusion of PineDrama: all reports submitted before 02 Dec 2026, 11:59pm (GMT+8) related to PineDrama (AID=845221) remain in scope; reports submitted after this date are excluded from the program.", "out_of_scope_host"),
    ("TT-EX-05", "Memory Corruption Exclusions on TikTok Effects: all reports submitted after 19 Nov 2026 11:59pm (GMT+8) concerning memory corruption vulnerabilities in TikTok Effects will be temporarily excluded from the program until further notice.", "memory_corruption"),
    ("TT-EX-06", "IDOR / Privilege Exclusion / BOLA Exclusion on TikTok Partner Shop API: all reports submitted after 12 March 2024, 11:59pm (GMT+8) will be excluded from the program.", "idor"),
    ("TT-EX-07", "CSRF Exclusions on all TikTok Products: all reports submitted after 4 July 2023, 11:59pm (GMT+8) on any region of TikTok products are not eligible for bounty.", "csrf"),
    ("TT-EX-08", "Insecure file uploads leading to XSS on the CDN domain: the finding will only be considered acceptable if it clearly demonstrates a direct impact on in-scope domains.", "xss"),
], [], "Read 2026-12-09 from the programme's policy page and its own CSV asset export. TT-EX-01 closes one asset, academy-outbound-ads.tiktok.com, which the export flags ineligible while the other 34 stay eligible; the earlier reading of this clause as applying to every class, and the note that the programme is closed to every new report, were not supported by the page and are withdrawn. Eight exclusions, each naming its own asset, category or date. Paid $636,200 in the 90 days before the read.")

R["cloudinary"] = ("Bugcrowd", "https://bugcrowd.com/engagements/cloudinary", "ok", [
    ("CL-EX-01", "Any domain/property of Cloudinary not listed in the targets section is out of scope.", "out_of_scope_host"),
], [], "Asset-based only: support.cloudinary.com and wiki.cloudinary.com are the two named exclusions. No class-based list published.")

R["doctolib"] = ("YesWeHack", "https://yeswehack.com/programs/doctolib-public-bug-bounty-program", "ok", [
    ("DC-EX-01", "community.doctolib.com | .fr | .de | .it", "out_of_scope_host"),
    ("DC-EX-02", "info.doctolib.com | .fr | .de | .it", "out_of_scope_host"),
    ("DC-EX-03", "status.doctolib.com | .fr | .it", "out_of_scope_host"),
], [], "Asset-based only. No class-based list published.")

R["ably"] = ("Ably VDP", "https://ably.com/disclosure", "partial", [
    ("AB-EX-01", "All other domains and services not mentioned above are out of scope, including: applications or services that are not customer facing", "out_of_scope_host"),
    ("AB-EX-02", "Ably subdomains or functionality served by third parties", "third_party_service"),
    ("AB-EX-03", "reports from the ably-cli", "out_of_scope_host"),
    ("AB-EX-04", "reports from the ably-server", "out_of_scope_host"),
    ("AB-EX-05", "Ably's client SDKs and reference or sample code.", "out_of_scope_host"),
], [], "There is an `## Exclusions` section after the part this fetch returned. Partial read: five clauses recorded from the scope section, the exclusions section recorded as not read.")

R["volkis"] = ("Self-run VDP", "https://www.volkis.com.au/vulnerability-disclosure/", "ok", [
    ("VK-EX-01", "*.volkis.io", "out_of_scope_host"),
    ("VK-EX-02", "Social engineering of any kind", "social_engineering"),
    ("VK-EX-03", "Physical attacks against Volkis, its employees, or any property belonging to Volkis or its employees", "physical"),
    ("VK-EX-04", "(Distributed) Denial of Service of any kind", "dos"),
    ("VK-EX-05", "Actions that violate Australian law", "illegal_action"),
    ("VK-EX-06", "Although submissions with no impact will be reviewed, they are unlikely to be accepted as part of this program.", "theoretical_no_exploit"),
], [], "A disclosure policy rather than a bounty programme. No money is published, so the register is complete and the payout is zero.")

R["ssv"] = ("Immunefi", "https://immunefi.com/bug-bounty/ssvnetwork/information/", "ok", [
    ("SV-EX-01", "Any vulnerability identified in these reports that remains unfixed, or any issue documented on docs.ssv.network or within any branch of the specified repository, is strictly ineligible for a reward.", "crypto_audit_known"),
    ("SV-EX-02", "A functional Proof of Concept (PoC) is a condition precedent for reward eligibility across Critical, High, Medium, and Low severity levels for Smart Contracts.", "poc_missing"),
    ("SV-EX-03", "The public disclosure of any vulnerability is prohibited without the express authorization of the SSV DAO Grants Committee.", "disclosure_without_consent"),
], [], "Smart-contract programme: the audit-report exclusion is the binding one. Reward pool capped at 150,000 SSV tokens.")

R["ankr"] = ("Immunefi", "https://immunefi.com/bug-bounty/ankr/information/", "ok", [
    ("AK-EX-01", "The following vulnerabilities marked in https://www.ankr.com/docs/staking/extra/audit-reports/ are not eligible for a reward.", "crypto_audit_known"),
], [], "Audit-report exclusion only. No class-based list published.")

R["capital"] = ("Intigriti", "https://app.intigriti.com/programs/capitalcom/capitalcom/detail", "partial", [
    ("CP-EX-01", "Non-production, intentionally exposed services, known issues, and duplicates are excluded.", "out_of_scope_host, duplicate"),
], [], "The page returned the WAF-bypass programme text; the full out-of-scope list sits behind the Intigriti page body this fetch did not return. Partial read: one clause.")

R["make-com"] = ("Self-run", "https://www.make.com/en/security", "ok", [], [], "The security page publishes a compliance posture and **no exclusion list**. Absence recorded 2026-12-06. The programme is run over email (`bounty@make.com`), so the only published terms are what that mailbox says, and we hold none of them.")

R["automattic"] = ("HackerOne", "https://hackerone.com/automattic", "unreadable", [], [], "**Unreadable 2026-12-06**: the page returned the HackerOne application shell and no policy text (the same fetch returned the full policy for gitlab and vercel, so this is a per-programme render, not a block on the domain). Absence of a register is recorded as unreadable, not as no exclusions.")

R["litellm"] = ("HackerOne VDP", "https://hackerone.com/litellm", "unreadable", [], [], "**Unreadable 2026-12-06**: HTTP 403. No register. The estate's own note says the VDP route may pay nothing for the source asset, which is a money question the register cannot answer.")

R["rowi"] = ("Standoff 365", "https://bugbounty.standoff365.com/en-US/programs/rowi/", "unreadable", [], [], "**Unreadable 2026-12-06**: the page returned a JavaScript shell with no policy text. No register.")

R["google-vrp"] = ("Google Bug Hunters", "https://bughunters.google.com/", "partial", [
    ("GG-EX-01", "Google's VRP rules are published per product at bughunters.google.com/about/rules, not on the hub page", "out_of_scope_host"),
], [], "The hub page carries no rules. The per-product rules pages were not read tonight. Partial read, and the pointer is recorded so the next read is one fetch.")

STATUS_WORD = {
    "ok": "read in full",
    "partial": "partially read",
    "unreadable": "not readable",
}


def emit(root, slug, data):
    platform, url, status, clauses, bars, note = data
    lines = []
    lines.append(f"# {slug}: the exclusion register\n")
    lines.append("Machine-readable form of what this programme publishes about what it will not pay for.")
    lines.append("`scripts/ahead.py` reads the table: a filing whose declared class is in a `kills` cell is refused,")
    lines.append("and the clause id is quoted back with the refusal.\n")
    lines.append(f"- Platform: {platform}")
    lines.append(f"- Source: {url}")
    lines.append(f"- Read: {READ} ({STATUS_WORD[status]})")
    lines.append(f"- Clauses: {len(clauses)}  Bars: {len(bars)}\n")
    lines.append(note + "\n")
    if clauses:
        lines.append("| clause | quote | kills |")
        lines.append("| --- | --- | --- |")
        for cid, quote, kills in clauses:
            lines.append(f"| {cid} | {quote} | {kills} |")
        lines.append("")
    else:
        lines.append("**No clauses.** Nothing in this register can refuse a filing.\n")
    if bars:
        lines.append("## Bars (a hold, not a kill)\n")
        lines.append("| bar | quote |")
        lines.append("| --- | --- |")
        for bid, quote in bars:
            lines.append(f"| {bid} | {quote} |")
        lines.append("")
    lines.append("## Ambiguities, written down rather than resolved\n")
    amb = AMBIG.get(slug)
    if amb:
        for a in amb:
            lines.append(f"- {a}")
    else:
        lines.append("- None recorded on this pass.")
    lines.append("")
    path = os.path.join(root, "programmes", slug, "EXCLUSIONS.md")
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as fh:
        fh.write("\n".join(lines) + "\n")


AMBIG = {
    "superdrug": [
        "SD-EX-04 and SD-EX-05 both turn on whether the payload is *usable*. The programme does not define usable, so the gate refuses the class and a person decides whether the payload crosses it. This is the ambiguity that let F9 sit as ready to file for two weeks.",
        "SD-EX-09 (\"no realistic exploit scenario\") can swallow almost anything we file if the triager reads it broadly. The gate treats it as a hold on a missing attacker win, not as a kill, because the fix is usually to find the consequence rather than to drop the candidate.",
    ],
    "wordpress-plugins": [
        "WF-EX-10 (\"Missing Authorization\") does not say whether it covers a missing *ownership* check by an authenticated role, or only the unauthenticated case. wc-vendors is the first kind. Under the narrow reading it survives; under the broad reading it dies. We do not get to choose the reading, so the gate refuses and the refusal is recorded rather than argued.",
        "WF-EX-16 names Contributor and Author. WC Vendors' vendor role is neither, and is not a default registration role either. Whether it counts as \"mid-level authentication\" is not answered by the page.",
        "WF-EX-07 (\"Reflected Cross-Site Scripting\") is listed as a class, not as a severity. A reflected XSS with a proven admin-context chain is still a reflected XSS on this page's wording.",
    ],
    "gitlab": [
        "GL-EX-03 excludes \"user content on GitLab.com (for example, a user that is not using proper permissions on their projects)\". A guest reading another group's private jar through a virtual registry is not obviously that case, and not obviously outside it. The page's own design-review language is absent, so the design question the estate already flagged is not answered by the register.",
    ],
    "tiktok": [
        "TT-EX-01 is narrow: its row on the policy page is titled \"Exclusion of academy-outbound-ads.tiktok.com\", and the export shows that one asset flagged ineligible while 34 stay eligible. The updates entry that quotes the same cutoff adds \"related to the platform\" without naming a programme, so whether anything beyond that one asset was meant is not answered by the page. One message to triage settles it; until then TikTok is treated as live with that host closed.",
        "TT-EX-01, TT-EX-04 and TT-EX-05 are dated and can lift. If the programme lifts one, this register is wrong the day it lifts, and nothing in the estate would notice. That is what the read date and the staleness check are for.",
    ],
    "mattermost": [
        "The programme publishes no class-based exclusions. Four reports in the estate sit in a class the page never mentions, so the gate passes them and cannot tell us whether they will be accepted. A pass here means \"no published clause forbids it\", never \"it is valid\".",
    ],
}


def protected(root):
    """Registers whose header marks them DRAFT or PARTIAL: hand-built, not to be replaced."""
    out = []
    for slug in R:
        path = os.path.join(root, "programmes", slug, "EXCLUSIONS.md")
        if os.path.exists(path):
            with open(path, encoding="utf-8") as fh:
                head = fh.readline().upper()
            if "DRAFT" in head or "PARTIAL" in head:
                out.append(path)
    return out


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    override = "--overwrite-draft" in sys.argv[1:]
    root = args[0] if args else "/tmp/estate"
    held = protected(root)
    if held and not override:
        print("refusing to run: these registers are marked DRAFT or PARTIAL in their header and were")
        print("built by hand, so regenerating would replace the reasoning behind a refusal:")
        for h in held:
            print("  " + h)
        print("nothing was written. Pass --overwrite-draft to replace them on purpose.")
        sys.exit(2)
    for slug, data in R.items():
        emit(root, slug, data)
    print(f"wrote {len(R)} registers under {root}/programmes/*/EXCLUSIONS.md")
    ok = sum(1 for d in R.values() if d[2] == "ok")
    part = sum(1 for d in R.values() if d[2] == "partial")
    unread = sum(1 for d in R.values() if d[2] == "unreadable")
    withc = sum(1 for d in R.values() if d[3])
    nocl = sum(1 for d in R.values() if d[2] == "ok" and not d[3])
    print(f"  read in full {ok}, partial {part}, unreadable {unread}")
    print(f"  with at least one clause {withc}; read in full and publishing none {nocl}")


if __name__ == "__main__":
    main()
