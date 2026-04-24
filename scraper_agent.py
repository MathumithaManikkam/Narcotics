import requests
import time
import datetime

# Proxy settings (optional)
USE_PROXY = True
PROXY_PORT = 9150

proxies = {
    "http": f"socks5h://127.0.0.1:{PROXY_PORT}",
    "https": f"socks5h://127.0.0.1:{PROXY_PORT}"
} if USE_PROXY else None

headers = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"
}

# Advanced Keyword Database
DATABASE = {
    "Narcotics": ["pills", "weed", "cocaine", "vape", "heroin", "mdma"],
    "Scams/Financial": ["bitcoin", "wallet", "escrow", "mixing", "untraceable"],
    "General Privacy": ["tor", "browser", "privacy", "secure"]
}


def scraper_agent(url):
    """Agent 1: Fetch webpage"""
    response = requests.get(
        url,
        proxies=proxies,
        headers=headers,
        timeout=45
    )
    return response.status_code, response.text.lower()


def classifier_agent(content):
    """Agent 2: Analyze content"""
    findings = []
    risk_score = 0

    for category, keywords in DATABASE.items():
        matches = [w for w in keywords if w in content]

        if matches:
            findings.append(f"{category}: {matches}")

            if category == "Narcotics":
                risk_score += len(matches) * 5
            else:
                risk_score += len(matches) * 2

    return risk_score, findings


def report_agent(url, status, score, findings):
    """Agent 3: Save report"""
    with open("final_scan_report.txt", "a", encoding="utf-8") as f:
        f.write(f"\nTime: {datetime.datetime.now()}\n")
        f.write(f"URL: {url}\n")
        f.write(f"Status: {status}\n")
        f.write(f"Score: {score}\n")
        f.write(f"Findings: {findings}\n")
        f.write("-" * 60 + "\n")


def master_agent_scanner(url_list):
    print(f"\n🕵️ MASTER AGENT: Starting Bulk Scan on {len(url_list)} links...")
    print("=" * 60)

    final_results = []

    for url in url_list:

        print(f"🔍 Scanning: {url[:40]}...")

        try:
            status_code, content = scraper_agent(url)

            if status_code == 200:

                score, findings = classifier_agent(content)

                status = (
                    "🚨 HIGH RISK" if score > 10 else
                    "⚠️ MEDIUM RISK" if score > 0 else
                    "✅ LOW RISK"
                )

                final_results.append({
                    "url": url,
                    "status": status,
                    "score": score
                })

                print(f"   Done! Status: {status} | Score: {score}")

                report_agent(url, status, score, findings)

            else:
                print(f"   ❌ Site Down (Code: {status_code})")

        except requests.exceptions.ProxyError:
            print("   ⚠️ Proxy error – check Tor/SOCKS proxy")

        except requests.exceptions.Timeout:
            print("   ⚠️ Timeout error")

        except Exception as e:
            print(f"   ⚠️ Error: {e}")

        time.sleep(1)

    # FINAL SUMMARY
    print("\n" + "=" * 20 + " FINAL SUMMARY REPORT " + "=" * 20)

    for res in final_results:
        print(
            f"Link: {res['url'][:30]}... | "
            f"Risk: {res['status']} ({res['score']})"
        )

    print("=" * 60)


# Safe demo links
links_to_scan = [
    "https://check.torproject.org/",
    "https://example.com"
]

master_agent_scanner(links_to_scan)