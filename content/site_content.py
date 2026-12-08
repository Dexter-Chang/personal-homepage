SITE_CONTENT = {
    "seo": {
        "description": {
            "zh": "Dexter Chang 的個人網站，整合作品展示、技術筆記與 Obsidian 發布內容。",
            "en": "Dexter Chang's portfolio site for projects, technical notes, and curated Obsidian content.",
        }
    },
    "profile": {
        "name": "Dexter Chang",
        "badge": {
            "zh": "Editorial Portfolio / Streamlit",
            "en": "Editorial Portfolio / Streamlit",
        },
        "heroLead": {
            "zh": "協助團隊把 API 串接、自動化流程與資料工作流整理成可交付的實作成果。",
            "en": "Helping teams turn API integrations, automation workflows, and data pipelines into deliverable implementation work.",
        },
        "role": {
            "zh": "Python 整合與自動化工程師",
            "en": "Python integration and automation engineer",
        },
        "summary": {
            "zh": "我擅長把分散的需求拆成可實作的流程，處理 API mapping、資料交換、自動化腳本與交付整理，讓成果能被看懂、接手與延伸。",
            "en": "I break scattered requirements into implementation-ready workflows, covering API mapping, data exchange, automation scripts, and delivery handoff so the result is easier to understand and extend.",
        },
        "focusCards": [
            {
                "title": {
                    "zh": "API 整合",
                    "en": "API integration",
                },
                "description": {
                    "zh": "第三方服務串接、欄位 mapping 與 webhook 流程整理。",
                    "en": "Third-party integrations, field mapping, and webhook flow design.",
                },
            },
            {
                "title": {
                    "zh": "自動化流程",
                    "en": "Automation workflow",
                },
                "description": {
                    "zh": "將重複性作業整理成腳本、批次流程與可維護的工具。",
                    "en": "Turn repetitive tasks into scripts, batch jobs, and maintainable tooling.",
                },
            },
            {
                "title": {
                    "zh": "案例與內容",
                    "en": "Cases and content",
                },
                "description": {
                    "zh": "用作品拆解與技術筆記讓合作方快速理解你的判斷與做法。",
                    "en": "Use case studies and notes to make your decisions and implementation style easy to evaluate.",
                },
            },
        ],
        "availability": {
            "zh": "目前可承接 API integration、自動化腳本、資料工作流優化，以及以作品與內容呈現技術能力的網站整理。",
            "en": "Available for API integration, automation scripts, data workflow optimization, and technical portfolio websites that present delivery work clearly.",
        },
        "locationLabel": {
            "zh": "地區",
            "en": "Location",
        },
        "workType": {
            "zh": "可承接自由接案",
            "en": "Open to freelance work",
        },
        "location": "Taiwan",
        "heroBadges": [
            "API Integration",
            "Automation Workflow",
            "Backend Delivery",
            "Knowledge Publishing",
        ],
        "profileLinksTitle": {
            "zh": "快速認識我",
            "en": "Profile links",
        },
        "demoLinksTitle": {
            "zh": "直接看作品",
            "en": "See the work",
        },
        "profileLinks": [
            {
                "label": {"zh": "GitHub", "en": "GitHub"},
                "href": "https://github.com/Dexter-Chang",
                "primary": True,
            },
            {
                "label": {"zh": "LinkedIn", "en": "LinkedIn"},
                "href": "https://www.linkedin.com/in/dexterchang/",
                "primary": False,
            },
        ],
        "demoLinks": [
            {
                "label": {"zh": "AI 交接案例", "en": "AI Handoff Demo"},
                "href": "https://github.com/Dexter-Chang/ai-handoff-workflow-demo",
                "primary": True,
            },
            {
                "label": {"zh": "OmniFlow", "en": "OmniFlow"},
                "href": "https://github.com/Dexter-Chang/omniflow-business-sync-demo",
                "primary": False,
            },
            {
                "label": {"zh": "API Demo", "en": "API Demo"},
                "href": "https://api-integration-workflow-demo.whotiger.com/",
                "primary": False,
            },
            {
                "label": {"zh": "Automation Demo", "en": "Automation Demo"},
                "href": "https://python-file-web-automation-demo.whotiger.com/",
                "primary": False,
            },
        ],
    },
    "services": {
        "eyebrow": {"zh": "服務項目", "en": "Services"},
        "title": {
            "zh": "目前可協助的核心方向",
            "en": "Core areas I can help with",
        },
        "items": [
            {
                "number": "01",
                "title": {"zh": "API 串接與系統同步", "en": "API integration and system sync"},
                "description": {
                    "zh": "整合第三方服務、設計 webhook 流程、整理 request/response mapping，讓資料交換更穩定。",
                    "en": "Integrate third-party services, design webhook flows, and structure request/response mapping for more stable data exchange.",
                },
            },
            {
                "number": "02",
                "title": {
                    "zh": "自動化流程與資料工作流",
                    "en": "Automation workflows and data pipelines",
                },
                "description": {
                    "zh": "把重複作業整理成可持續執行的腳本與流程，包含清理、轉換、匯出與批次任務。",
                    "en": "Turn repetitive operations into maintainable scripts and workflows, including cleanup, transformation, exports, and batch jobs.",
                },
            },
            {
                "number": "03",
                "title": {
                    "zh": "內容型技術網站與案例呈現",
                    "en": "Content-driven technical websites and case presentation",
                },
                "description": {
                    "zh": "協助把作品、實作思路與技術筆記整理成清楚的品牌入口，適合接案型個人網站。",
                    "en": "Package projects, implementation thinking, and technical notes into a clear personal brand entry point for freelance work.",
                },
            },
        ],
    },
    "projects": [
        {
            "tag": {"zh": "精選案例", "en": "Featured demo"},
            "title": {
                "zh": "AI Handoff Workflow Demo",
                "en": "AI Handoff Workflow Demo",
            },
            "description": {
                "zh": "換 AI 不斷線：把 ChatGPT 做到一半的工作，用交接單交給 Claude 接手，附實際操作截圖與「有交接、沒交接」的對照；另附 Google 表單＋Gemini 自動分類報名、寄確認信的 Apps Script 實測案例。",
                "en": "Switch AI tools without losing context: a ChatGPT-to-Claude handoff with real screenshots comparing runs with and without a handoff note, plus a tested Apps Script workflow that classifies Google Form sign-ups with Gemini and sends confirmation emails.",
            },
            "stack": ["ChatGPT", "Claude", "Google Apps Script", "Gemini API"],
            "links": [
                {
                    "label": {"zh": "GitHub Repo", "en": "GitHub Repo"},
                    "href": "https://github.com/Dexter-Chang/ai-handoff-workflow-demo",
                },
            ],
        },
        {
            "tag": {"zh": "精選案例", "en": "Featured demo"},
            "title": {
                "zh": "OmniFlow Business Sync Demo",
                "en": "OmniFlow Business Sync Demo",
            },
            "description": {
                "zh": "業務資料同步服務：接收工單或潛在客戶資料，驗證後交給 AI 分類，AI 服務失敗時自動改用備用方案，再交給 n8n 工作流程分派，每次執行都留下追蹤紀錄。",
                "en": "A business data sync service: it validates incoming tickets or leads, classifies them with AI providers (falling back automatically when one fails), hands them to an n8n workflow, and records a trace for every run.",
            },
            "stack": ["FastAPI", "n8n", "AI Provider Fallback", "GitHub Actions CI"],
            "links": [
                {
                    "label": {"zh": "GitHub Repo", "en": "GitHub Repo"},
                    "href": "https://github.com/Dexter-Chang/omniflow-business-sync-demo",
                },
            ],
        },
        {
            "tag": {"zh": "精選案例", "en": "Featured demo"},
            "title": {
                "zh": "API Integration Workflow Demo",
                "en": "API Integration Workflow Demo",
            },
            "description": {
                "zh": "以 Python 與 FastAPI 展示第三方 API 串接流程，包含 request handling、response mapping、webhook flow 與驗證邏輯。",
                "en": "A Python and FastAPI demo focused on third-party API integration, request handling, response mapping, webhook flow, and validation logic.",
            },
            "stack": ["Python", "FastAPI", "Webhook", "Validation"],
            "links": [
                {
                    "label": {"zh": "GitHub Repo", "en": "GitHub Repo"},
                    "href": "https://github.com/Dexter-Chang/api-integration-workflow-demo",
                },
                {
                    "label": {"zh": "Live Demo", "en": "Live Demo"},
                    "href": "https://api-integration-workflow-demo.whotiger.com/",
                },
            ],
        },
        {
            "tag": {"zh": "精選案例", "en": "Featured demo"},
            "title": {
                "zh": "Python File Automation Demo",
                "en": "Python File Automation Demo",
            },
            "description": {
                "zh": "展示檔案與資料流程自動化能力，涵蓋批次整理、清理、合併與輸出報表等常見 automation 類型需求。",
                "en": "A demo that shows file and data workflow automation, including batch cleanup, merging, transformation, and reporting tasks.",
            },
            "stack": ["Python", "CSV / Excel", "Data Processing", "Automation"],
            "links": [
                {
                    "label": {"zh": "GitHub Repo", "en": "GitHub Repo"},
                    "href": "https://github.com/Dexter-Chang/python-file-web-automation-demo",
                },
                {
                    "label": {"zh": "Live Demo", "en": "Live Demo"},
                    "href": "https://python-file-web-automation-demo.whotiger.com/",
                },
            ],
        },
        {
            "tag": {"zh": "其他作品", "en": "More work"},
            "title": {
                "zh": "SecOps Incident Pipeline Demo",
                "en": "SecOps Incident Pipeline Demo",
            },
            "description": {
                "zh": "以設定檔驅動的 Python 資安事件處理流程：匯入多個來源的模擬事件，統一格式、補上使用者與設備資訊、關聯並去重、依規則評估風險，輸出排好優先順序的事件清單。",
                "en": "A config-driven Python pipeline that ingests synthetic security events from multiple sources, normalizes and enriches them, correlates related alerts, scores risk, and exports a triaged incident queue.",
            },
            "stack": ["Python", "YAML Config", "Data Pipeline", "Security Events"],
            "links": [
                {
                    "label": {"zh": "GitHub Repo", "en": "GitHub Repo"},
                    "href": "https://github.com/Dexter-Chang/secops-incident-pipeline-demo",
                },
            ],
        },
    ],
    "highlights": [
        {
            "title": {
                "zh": "把作品與思路一起交付",
                "en": "Deliver the implementation and the thinking behind it",
            },
            "description": {
                "zh": "不只展示成果，也會把資料流、驗證、錯誤處理與擴充方向說清楚，讓潛在合作方更容易評估。",
                "en": "Show not only the result, but also the data flow, validation, error handling, and extension path so collaborators can evaluate the work faster.",
            },
        },
        {
            "title": {
                "zh": "用知識內容放大品牌信任感",
                "en": "Use knowledge content to amplify trust",
            },
            "description": {
                "zh": "透過 Obsidian 筆記整理成可公開文章，讓網站不只是一張名片，而是一個持續累積的內容入口。",
                "en": "Convert curated Obsidian notes into public articles so the site becomes more than a business card and starts compounding as a content hub.",
            },
        },
        {
            "title": {
                "zh": "保持簡單可維護的內容架構",
                "en": "Keep the content architecture maintainable",
            },
            "description": {
                "zh": "首頁與作品內容由 Python 模組管理，筆記由 Markdown/frontmatter 管理，方便持續迭代。",
                "en": "Manage static site copy in Python modules and notes in Markdown/frontmatter so iteration stays fast and maintainable.",
            },
        },
    ],
    "about": {
        "sectionLabel": {"zh": "合作方式", "en": "How I work"},
        "title": {
            "zh": "以交付、維護與內容表達為核心的合作方式",
            "en": "A delivery-focused approach that values maintainability and clear communication",
        },
        "subtitle": {
            "zh": "這個版本的網站不只是自我介紹，也是一個內容平台，用來展示實作能力、案例思路與知識輸出。",
            "en": "This version of the site is not just an introduction. It is also a content platform for showing implementation ability, project reasoning, and knowledge sharing.",
        },
        "paragraphs": [
            {
                "zh": "我傾向先把需求拆成可交付的第一版，再設計資料流、例外處理與後續擴充方式，避免一開始就做過度複雜的解法。",
                "en": "I prefer scoping work into a deliverable first version, then shaping data flow, error handling, and expansion paths without overcomplicating the first step.",
            },
            {
                "zh": "當網站加入筆記內容後，案例與文章可以互相支撐，讓訪客不只看到作品連結，也能看到你如何思考與拆解問題。",
                "en": "When the site includes notes, projects and articles reinforce each other so visitors can see not only demos, but also how you reason through implementation problems.",
            },
        ],
        "focuses": [
            {
                "zh": "適合中小型 API integration、automation workflow 與內部工具流程整理",
                "en": "Best fit for small and medium API integration, automation workflow, and internal tooling projects",
            },
            {
                "zh": "優先交付可用版本，再逐步擴充",
                "en": "Prioritize a usable first version, then expand iteratively",
            },
            {
                "zh": "重視文件、handoff 與後續維護性",
                "en": "Care about documentation, handoff, and long-term maintainability",
            },
        ],
    },
    "contact": {
        "title": {"zh": "連結入口", "en": "Quick links"},
        "heading": {"zh": "個人頁面與作品入口", "en": "Profile and demo links"},
        "description": {
            "zh": "先從 GitHub、LinkedIn 與作品入口快速認識背景，再用文章內容了解實作細節與技術判斷。",
            "en": "Start with GitHub, LinkedIn, and demo links for a quick overview, then use the notes to understand implementation details and technical judgment.",
        },
        "groups": [
            {
                "key": "profile",
                "title": {"zh": "Profile", "en": "Profile"},
                "items": [
                    {
                        "label": {"zh": "GitHub", "en": "GitHub"},
                        "description": {
                            "zh": "查看公開專案與程式碼",
                            "en": "Review public repositories and source code",
                        },
                        "href": "https://github.com/Dexter-Chang",
                    },
                    {
                        "label": {"zh": "LinkedIn", "en": "LinkedIn"},
                        "description": {
                            "zh": "查看經歷與專業背景",
                            "en": "View work history and professional background",
                        },
                        "href": "https://www.linkedin.com/in/dexterchang/",
                    },
                ],
            },
            {
                "key": "demo",
                "title": {"zh": "Demos", "en": "Demos"},
                "items": [
                    {
                        "label": {"zh": "AI 交接案例", "en": "AI Handoff Demo"},
                        "description": {
                            "zh": "查看 ChatGPT→Claude 交接與 Apps Script 案例",
                            "en": "Explore the ChatGPT-to-Claude handoff and Apps Script case",
                        },
                        "href": "https://github.com/Dexter-Chang/ai-handoff-workflow-demo",
                    },
                    {
                        "label": {"zh": "OmniFlow", "en": "OmniFlow"},
                        "description": {
                            "zh": "查看業務資料同步與 n8n 工作流程",
                            "en": "Explore the business data sync and n8n workflow demo",
                        },
                        "href": "https://github.com/Dexter-Chang/omniflow-business-sync-demo",
                    },
                    {
                        "label": {"zh": "API Demo", "en": "API Demo"},
                        "description": {
                            "zh": "查看 API 串接工作流展示",
                            "en": "Explore the API integration workflow demo",
                        },
                        "href": "https://api-integration-workflow-demo.whotiger.com/",
                    },
                    {
                        "label": {"zh": "Automation Demo", "en": "Automation Demo"},
                        "description": {
                            "zh": "查看 Python 自動化展示",
                            "en": "Explore the Python automation workflow demo",
                        },
                        "href": "https://python-file-web-automation-demo.whotiger.com/",
                    },
                ],
            },
        ],
    },
}
