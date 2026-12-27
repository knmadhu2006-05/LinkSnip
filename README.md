# LinkSnip - Serverless URL Shortener

## Week 1: Safe Cloud Setup & Landing Page

LinkSnip is a URL shortener landing page built for Week 1 of the SkillMe AWS Internship.

## Live Demo
https://knmadhu2006-05.github.io/LinkSnip/

## Screenshot
![LinkSnip Demo](Screenshot%20(135).png)

## Tech Stack
- HTML, CSS, JavaScript
- GitHub Pages (frontend hosting)
- Planned AWS stack: Amazon S3, API Gateway, AWS Lambda, DynamoDB

## Week 1 Scope & Hosting Note
- The frontend accepts a long URL, generates a placeholder short link without reloading the page, and supports one-click copy.
- **AWS Status:** Account activation paused at the payment verification step ($1 temporary hold / UPI AutoPay or card required). The live demo is hosted on **GitHub Pages** for Week 1 while AWS S3, IAM, and Budgets setup is pending.

## Planned Serverless Architecture
User → S3 Landing Page → API Gateway → AWS Lambda → DynamoDB

1. User enters a long URL on the landing page.
2. Frontend calls API Gateway.
3. Lambda generates a unique short code.
4. DynamoDB stores the mapping between the short code and original URL.
5. Frontend returns the shortened link.
## Internship

This project was built during the remote [AWS internship](https://www.skill-me-intern.in/internships/cloud-aws?utm_source=github&utm_medium=readme&utm_campaign=project_readme) at [SkillMe](https://www.skill-me-intern.in/?utm_source=github&utm_medium=readme). Each weekly milestone was reviewed and approved by the SkillMe team.

[![SkillMe AWS internship](https://img.shields.io/static/v1?label=SkillMe&message=AWS%20internship&color=4f46e5)](https://www.skill-me-intern.in/portfolio.html?student_id=1337)

Verified Proof of Work: https://www.skill-me-intern.in/portfolio.html?student_id=1337
## Week 2 — Serverless API (Lambda & API Gateway)

- Added `lambda/shorten.py` (`POST /shorten`) to return a 6-character code with CORS headers.
- Added `lambda/redirect.py` (`GET /{code}`) for `302` redirects and an HTML `404` page.
- Added `local_server.py` for local testing without AWS card/UPI verification.

### Why newly generated codes don't redirect yet
`shorten` and `redirect` are stateless functions with no shared memory, so codes created by `POST /shorten` are not stored in `redirect`'s hardcoded dictionary. Persistent storage with **DynamoDB** comes in **Week 3**.
## Internship

This project was built during the remote [AWS internship](https://www.skill-me-intern.in/internships/cloud-aws?utm_source=github&utm_medium=readme&utm_campaign=project_readme) at [SkillMe](https://www.skill-me-intern.in/?utm_source=github&utm_medium=readme). Each weekly milestone was reviewed and approved by the SkillMe team.

[![SkillMe AWS internship](https://img.shields.io/static/v1?label=SkillMe&message=AWS%20internship&color=4f46e5)](https://www.skill-me-intern.in/portfolio.html?student_id=1337)

Verified Proof of Work: https://www.skill-me-intern.in/portfolio.html?student_id=1337

## Week 3 — DynamoDB Storage & Bad Input Handling
- **Table design:** `links` table with partition key `code` (string, on-demand), simulated locally via `links.json`.
- **Least-privilege IAM:** `iam/shorten-policy.json` (`dynamodb:PutItem`) and `iam/redirect-policy.json` (`dynamodb:GetItem`).
- **Validation & error handling:** Rejects non-`http(s)` or invalid URLs with `400`, uses conditional writes (`attribute_not_exists(code)`), returns `404` on unknown codes, and returns friendly `500` responses on unexpected errors.
