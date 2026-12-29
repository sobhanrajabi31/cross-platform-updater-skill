<div align="center">

<h1>🛡️ اسکیل آپدیتر کراس‌پلتفرم</h1>

<p><strong>کراس‌پلتفرم · امضای Ed25519 · SemVer چندکاناله · قفل Rollback · بازگشت خودکار هنگام کرش</strong></p>

<p>
  <a href="https://github.com/sobhanrajabi31/cross-platform-updater-skill/releases"><img src="https://img.shields.io/badge/VERSION-v1.0.0-1f6feb?style=for-the-badge&logo=github" alt="Version v1.0.0" /></a>
  <a href="./LICENSE"><img src="https://img.shields.io/badge/LICENSE-Apache--2.0-3fb950?style=for-the-badge" alt="Apache-2.0 License" /></a>
  <img src="https://img.shields.io/badge/SPEC-Agent%20Skills-79c0ff?style=for-the-badge" alt="Agent Skills Spec" />
  <a href="https://sobhanrajabi31.github.io/cross-platform-updater-skill/?lang=fa"><img src="https://img.shields.io/badge/DOCS-Live%20Site-21262d?style=for-the-badge&logo=readthedocs&logoColor=white" alt="Live Docs" /></a>
</p>

<p>
  <img src="https://img.shields.io/badge/PLATFORMS-Win%20%7C%20macOS%20%7C%20Linux-2ea043?style=for-the-badge" alt="Platforms" />
  <img src="https://img.shields.io/badge/CRYPTO-Ed25519%20%2B%20SHA--256-d29922?style=for-the-badge" alt="Ed25519 + SHA-256" />
  <a href="./CONTRIBUTING.md"><img src="https://img.shields.io/badge/PRS-Welcome-3fb950?style=for-the-badge&logo=github" alt="PRs Welcome" /></a>
</p>

<p>
  <a href="https://github.com/sobhanrajabi31/cross-platform-updater-skill/actions/workflows/validate-skill.yml"><img src="https://github.com/sobhanrajabi31/cross-platform-updater-skill/actions/workflows/validate-skill.yml/badge.svg?branch=main" alt="Validate Skill" /></a>
  <img src="https://img.shields.io/badge/Antigravity-1f2937?style=flat-square" alt="Antigravity" />
  <img src="https://img.shields.io/badge/Claude%20Code-d97757?style=flat-square&logo=claude&logoColor=white" alt="Claude Code" />
  <img src="https://img.shields.io/badge/Cursor-111827?style=flat-square&logo=cursor&logoColor=white" alt="Cursor" />
  <img src="https://img.shields.io/badge/Codex-0f766e?style=flat-square" alt="Codex" />
  <img src="https://img.shields.io/badge/Gemini%20CLI-2563eb?style=flat-square&logo=googlegemini&logoColor=white" alt="Gemini CLI" />
  <img src="https://img.shields.io/badge/skills.sh-374151?style=flat-square" alt="skills.sh" />
</p>

<p>یک <strong>Agent Skill</strong> در سطح تولید برای طراحی، پیاده‌سازی و ممیزی یک <strong>آپدیتر خودکار امن و کراس‌پلتفرم</strong> برای اپلیکیشن‌های دسکتاپ و CLI در هر زبانی.</p>

<p>
  <a href="https://sobhanrajabi31.github.io/cross-platform-updater-skill/?lang=fa">📖 مستندات زنده و شبیه‌ساز</a> ·
  <a href="#نصب-سریع">⚡ نصب سریع</a> ·
  <a href="#معماری-کلی">🧩 معماری</a> ·
  <a href="#تضمینهای-امنیتی-و-مهندسی">🛡️ تضمین‌های امنیتی</a> ·
  <a href="./SECURITY.md">🔒 سیاست امنیتی</a>
</p>

<p>
  <a href="./README.md">English</a> · <strong>فارسی</strong>
</p>

</div>

---

<p align="center">
  <img src="./assets/banner.svg" alt="بنر اسکیل آپدیتر کراس‌پلتفرم" width="100%" />
</p>

<div dir="rtl">

## معماری کلی

</div>

```mermaid
flowchart LR
    GH["GitHub Releases\n(Archive + SHA256SUMS.txt + .sig)"] -->|HTTPS allowlist\nETag / 304 cache| App["Program 1\nMain Application"]
    App -->|"Ed25519 verify-before-parse\n64 KB streaming SHA-256"| Stage["update-staging-<pid>"]
    App -->|"--token-stdin\n(piped secret, no argv)"| Upd["Program 2\nStandalone Updater"]
    Upd -->|"exit_for_update <token>"| App
    Upd -->|"Atomic swap (.old backup)\n+ PING/PONG health check"| App
    Upd -.->|"Crash / timeout\nauto-rollback .old -> target"| App
```

<div dir="rtl">

## تضمین‌های امنیتی و مهندسی

| ستون | تضمین |
| :--- | :--- |
| **معماری دوبرنامه‌ای** | هر دو برنامه `MainApp` و `Updater` (حالت `--silent` و کنسول تعاملی) کنار هم داخل آرشیو هر پلتفرم عرضه می‌شوند. |
| **احراز اصالت قبل از خواندن** | بررسی اجباری امضای **Ed25519** فایل `SHA256SUMS.txt.sig` با کلید عمومی کامپایل‌شده، دقیقاً **قبل** از پارس کردن `SHA256SUMS.txt`. |
| **بررسی در زمان ثابت** | هش‌های SHA-256 و توکن ۱۲۸بیتی خروج در زمان ثابت بررسی می‌شوند؛ توکن فقط از طریق `--token-stdin` منتقل می‌شود و هرگز در آرگومان خط فرمان قرار نمی‌گیرد. |
| **سخت‌سازی شبکه** | فقط HTTPS، فهرست مجاز ۴ دامنه گیت‌هاب، رد کردن `@` userinfo، بررسی مجدد ریدایرکت‌ها و سقف حجم استریم (`128 B` امضا، `1 MB` چک‌سام، `4 MB` پاسخ API، `max_asset_mb` در بازه `10..=2048`). |
| **کانال‌های SemVer 2.0** | نسخه‌های پیش‌انتشار `vX.Y.Z-test.<N>` با ماتریس تصمیم قطعی ۴قانونی و فالبک `/releases/latest` که به لیست ارزیابی اضافه می‌شود. |
| **قفل Rollback ضدتغییر** | `lock_rollback` و `min_rollback_version` داخل هر دو باینری کامپایل می‌شوند (بدون فایل قفل روی دیسک)، با برچسب `Rollback-Lock` در ریلیزها و مرتب‌سازی ۵تایی. |
| **بازگشت خودکار هنگام کرش** | نسخه جدید باید زنده بماند و ظرف `10s` به‌مدت `1.5s` به `PING`/`PONG` پاسخ دهد؛ وگرنه `.old` بازگردانی می‌شود و `version.txt` دست‌نخورده می‌ماند. |
| **فاز ۰ فقط‌خواندنی** | اسکیل در نوبت اول **اجازه ویرایش هیچ فایلی** را ندارد؛ ابتدا مخزن را می‌خواند، معماری را توضیح می‌دهد و پس از تایید صریح کاربر شروع به کدنویسی می‌کند. |

---

## نصب سریع

### ابزار استاندارد Skills CLI
</div>

```bash
npx skills add sobhanrajabi31/cross-platform-updater-skill
```

<div dir="rtl">

### نصب برای هر Agent
پوشه `skills/cross-platform-updater` را در مسیر اسکیل‌های ابزار مورد نظرتان کپی کنید:

| ابزار | مسیر پروژه (Workspace) | مسیر سراسری (Global) |
| :--- | :--- | :--- |
| **Antigravity** | `.agents/skills/cross-platform-updater` | `~/.gemini/config/skills/cross-platform-updater` |
| **Claude Code** | `.claude/skills/cross-platform-updater` | `~/.claude/skills/cross-platform-updater` |
| **Cursor** | `.cursor/skills/cross-platform-updater` | `~/.cursor/skills/cross-platform-updater` |
| **Codex / Open Spec** | `.agents/skills/cross-platform-updater` | `~/.agents/skills/cross-platform-updater` |

**macOS / Linux (Bash / zsh):**
</div>

```bash
git clone https://github.com/sobhanrajabi31/cross-platform-updater-skill.git && mkdir -p .agents/skills && cp -R cross-platform-updater-skill/skills/cross-platform-updater .agents/skills/
```

<div dir="rtl">

**Windows (PowerShell):**
</div>

```powershell
git clone https://github.com/sobhanrajabi31/cross-platform-updater-skill.git; New-Item -ItemType Directory -Force .agents\skills | Out-Null; Copy-Item -Recurse -Force cross-platform-updater-skill\skills\cross-platform-updater .agents\skills\
```

<div dir="rtl">

---

## مثال‌های استفاده

- *«با استفاده از اسکیل `cross-platform-updater` یک آپدیتر خودکار کراس‌پلتفرم به این اپ دسکتاپ Rust اضافه کن.»*
- *«یک پایپ‌لاین ریلیز و آپدیتر امن با امضای Ed25519 و قابلیت rollback برای ابزار CLI دات‌نت/C# من طراحی کن.»*
- *«آپدیتر فعلی پروژه را طبق اصول امنیتی و IPC اسکیل `cross-platform-updater` بررسی کن.»*

---

## روند کار امن (Safe-by-Design)

1. **فاز ۰ (فقط‌خواندنی):** مخزن را بررسی می‌کند، معماری دوبرنامه‌ای را توضیح می‌دهد، ۹ سؤال تخصصی پروژه می‌پرسد (سیستم‌عامل‌ها، سطح دسترسی نصب، چیدمان فایل‌ها، نوع IPC، نام secret امضا و...) و **منتظر تایید می‌ماند**.
2. **فاز ۱ — هسته مشترک:** هویت نسخه، موتور تصمیم SemVer 2.0، قفل rollback، اعتبارسنج URL/رمزنگاری و تست‌های واحد.
3. **فاز ۲ — کلاینت اپلیکیشن اصلی:** `--version`، `version.txt`، کش ریلیزها، دانلود استریم 64 KB، لیسنر IPC، اجرای `--token-stdin` و پاک‌سازی startup.
4. **فاز ۳ — آپدیتر مستقل:** حالت `--silent` با health-check و بازگشت خودکار، حالت کنسول تعاملی، انتظار ایمن در برابر PID-reuse و جزییات ویندوز/یونیکس.
5. **فاز ۴ — اتوماسیون ریلیز CI:** امضای Ed25519، امضای مجدد macOS، برچسب `Rollback-Lock` و پاک‌سازی امن pre-release بعد از انتشار رسمی.

---

## ساختار اسکیل

</div>

```text
cross-platform-updater-skill/
├── assets/
│   └── banner.svg
├── scripts/
│   └── build_docs.py          # Zero-dependency GitHub Pages generator
└── skills/
    └── cross-platform-updater/
        ├── SKILL.md
        └── references/
            ├── architecture-and-ipc.md
            ├── security-and-signing.md
            ├── version-engine-and-rollback.md
            ├── platform-mechanics.md
            └── ci-release-automation.md
```

<div dir="rtl">

- [SKILL.md](./skills/cross-platform-updater/SKILL.md) — دستورالعمل اصلی، پروتکل فاز ۰، اصول سریع و نقشه پیاده‌سازی
- [architecture-and-ipc.md](./skills/cross-platform-updater/references/architecture-and-ipc.md) — قرارداد برنامه ۱ و ۲، `--token-stdin`، گزینه‌های IPC و بازگشت خودکار health-check
- [security-and-signing.md](./skills/cross-platform-updater/references/security-and-signing.md) — فهرست مجاز دامنه‌ها، احراز Ed25519 قبل از پارس، سقف حجم و اعتبارسنجی مسیر
- [version-engine-and-rollback.md](./skills/cross-platform-updater/references/version-engine-and-rollback.md) — کشف ریلیز، کش ETag، ماتریس ۴قانونی SemVer 2.0 و قفل rollback ضدتغییر
- [platform-mechanics.md](./skills/cross-platform-updater/references/platform-mechanics.md) — `noexec` یونیکس، retryهای Defender ویندوز، ایمنی PID-reuse و تطبیق دامنه‌ها
- [ci-release-automation.md](./skills/cross-platform-updater/references/ci-release-automation.md) — امضای ریلیز، امضای مجدد macOS و پاک‌سازی امن pre-release پس از انتشار

---

## مشارکت، امنیت و لایسنس

- مشارکت‌ها تحت لایسنس Apache-2.0 (بند ۵) پذیرفته می‌شوند — [CONTRIBUTING.md](./CONTRIBUTING.md) و [CODE_OF_CONDUCT.md](./CODE_OF_CONDUCT.md) را ببینید.
- برای گزارش خصوصی آسیب‌پذیری‌های امنیتی، به [SECURITY.md](./SECURITY.md) مراجعه کنید.
- حق نشر ۲۰۲۶ سبحان رجبی. منتشرشده تحت [Apache License, Version 2.0](./LICENSE) — برای جزییات اعتبار به [NOTICE](./NOTICE) مراجعه کنید.

</div>
