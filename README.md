# Exam Headlines 360: setup (no paid service needed to start)
1. Create a GitHub repository (private is fine) and upload these files, including the hidden .github folder.
2. Cloudflare dashboard > Workers & Pages > Pages > connect the repo. Build command: `python3 build.py`. Output folder: `site`. Choose the free plan.
3. In data/content.json set site_url and email.
4. Open /admin.html on your site. Use a fine-grained token limited to this one repo (Contents: read and write). It is not stored. Never share it.
5. Actions tab > Update news > Run workflow. It then runs every 3 hours. Official feed headlines and links publish automatically (set "auto": false to review first). Check the log for FAILED feeds.

## Needs your accounts
- Ads: apply to AdSense, then set adsense_client and adsense_slot. Approval is not guaranteed; maintain source-backed original content. Set up a consent message if you have EEA/UK visitors.
- Search: submit /sitemap.xml in Google Search Console.
- A custom domain costs money and is optional.

## Not included
Email alerts, payments, user logins, AI-written summaries.
The scheduled GitHub workflow refreshes public news feeds, judgment links and internship discovery every three hours. Unreviewed internship discoveries are retained for review and never shown as confirmed opportunities. Source-reviewed editorial posts (English news summaries, notes, MCQs) are stored in data/editorial.json. Recruitment and amendment records are maintained in data/recruitment.json. Do not label an opportunity open unless supported by the official notice. Check each source's reuse terms.
Check current free-plan limits and terms before launch.
