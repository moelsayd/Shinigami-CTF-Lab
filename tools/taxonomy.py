#!/usr/bin/env python3
"""The fixed skill taxonomy. Every room's skills[] must be a subset of DOMAINS."""

DOMAINS = [
    "Web",            # HTTP apps, injection, uploads, traversal
    "Identity",       # authn/authz, JWT, OAuth, SSO, IDOR, access control
    "Cloud",          # storage, IAM, metadata, containers, CI/CD infra
    "Network",        # DNS, vhosts, pivoting, internal services, proxies
    "Binary",         # memory, deserialisation, oracles, reversing
    "Mobile",         # APK, adb, mobile API
    "AI",             # prompt injection, tool abuse, RAG
    "Supply-Chain",   # build pipelines, registries, package trust
    "Business-Logic", # races, refunds, workflow abuse
    "Defense-Ops",    # deception, telemetry, forensics, noise
    "Recon",          # OSINT, historical artifacts, discovery
    "Crypto",         # keys, signatures, weak crypto
]

# keyword -> domain, used to map the old free-text skill strings
KEYWORDS = {
    "Web": ["sql", "injection", "xss", "upload", "traversal", "lfi", "ssrf", "xxe", "path",
            "directory", "fuzzing", "robots", "git", "backup", "config", "api", "graphql",
            "cache", "prototype", "crlf", "yaml", "pickle", "deserial", "template", "web"],
    "Identity": ["jwt", "oauth", "auth", "idor", "bola", "session", "token", "login",
                 "credential", "mass assignment", "role", "privilege", "password", "sso",
                 "access control", "identity"],
    "Cloud": ["cloud", "aws", "s3", "bucket", "iam", "metadata", "container", "docker",
              "kubernetes", "registry"],
    "Network": ["dns", "vhost", "pivot", "proxy", "ssh", "service discovery", "tcp",
                "network", "internal", "reverse proxy", "socket"],
    "Binary": ["pickle", "deserial", "padding", "oracle", "memory", "binary", "elf",
               "buffer", "rop", "crypto", "hash", "md5", "bcrypt"],
    "Mobile": ["apk", "android", "adb", "mobile", "suid"],
    "AI": ["prompt", "llm", "rag", "model"],
    "Supply-Chain": ["ci/cd", "ci", "pipeline", "supply chain", "registry", "package",
                     "artifact", "build"],
    "Business-Logic": ["race", "toctou", "concurrency", "business", "refund", "logic",
                       "workflow", "negative"],
    "Defense-Ops": ["deception", "canary", "telemetry", "noise", "forensic", "monitor",
                    "honeypot", "triage"],
    "Recon": ["recon", "osint", "discovery", "enumeration", "historical", "metadata",
              "client-side", "fingerprint", "triage", "pattern"],
    "Crypto": ["crypto", "signature", "key", "cipher", "hmac"],
}


def classify(texts):
    """Map a list of free-text skill strings to taxonomy domains (ordered, de-duplicated)."""
    found = []
    blob = " ".join(texts).lower()
    for domain in DOMAINS:
        for kw in KEYWORDS[domain]:
            if kw in blob:
                found.append(domain)
                break
    return found or ["Web"]


if __name__ == "__main__":
    import glob, json
    import collections
    cover = collections.defaultdict(collections.Counter)
    for path in glob.glob("*/[!.]*/room.json"):
        d = json.load(open(path))
        tags = classify(d.get("skills") or [])
        cover[d.get("level")][tuple(sorted(tags))] += 1
    for lvl, c in cover.items():
        print(lvl, dict(c))
