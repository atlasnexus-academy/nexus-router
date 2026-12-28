# Atlas Nexus — Nexus-Router（核心版 Core）

[English](README.md) | [繁體中文](README.zh-TW.md) | [简体中文](README.zh-CN.md)

**零依賴、確定性的 AI Agent「掃描深度 2」上下文路由引擎。**

大型常駐規則檔會讓每一輪提示詞都變得臃腫。向量檢索的結果有時難以預測或除錯。**Nexus-Router** 使用純文字 Markdown 與確定性關鍵字路由，因此你可以清楚看到注入了什麼、以及為什麼注入。在我們自己的長工作階段中，測得快取命中率為 91.5%–93.5%（見下方實測結果）。注入內容可追蹤。

---

## 三層極簡架構

1. **第 1 層｜常駐憲法（`POLICY.md`）**：只放團隊紅線與核心規範（500 字內），固定於提示詞前綴以吃滿快取。
2. **第 2 層｜進行式狀態板（`nexus_kb/SPRINT.md` + `WORK_LOG.md`）**：開局自動注入當下進度，搭配只追加不覆寫的工作日誌，多 Agent 協作不互蓋。
3. **第 3 層｜確定性路由引擎（`nexus_router.py`・掃描深度 2）**：
   - 僅掃描「最新一輪使用者輸入＋上一輪回覆」。
   - **英文整字邊界防誤觸**、**自動剝除檔案路徑**。
   - **單對話去重記憶**＋**單輪張數與字數雙重限流**。

---

## 5 分鐘快速上手

1. 將 `nexus-router/` 複製進你的專案目錄。
2. 依需求微調 `nexus_config.json`（資料夾名稱、單輪上限、排除關鍵字等）。
3. 在 `nexus_kb/roles/` 或 `nexus_kb/knowledge/` 放入你的 Markdown 卡片，並登記於 `nexus_kb/index.json`。
4. 將 `hooks.json` 掛載至支援 `SessionStart` / `PreInvocation` 的 Agent 執行環境即可啟動。
5. 直接執行零依賴互動示範，30 秒親眼驗證 4 項路由與防誤觸場景：

```bash
python demo.py
```

---

## 實測結果（作者本人工作階段）

測量範圍為長時間、多工具的 Agent 工作階段（累計 727 則訊息、302 次工具呼叫、86.1M 總詞元）：

* **Prompt 快取命中率**：**91.5% 一路攀升至 93.5% 巔峰**（85.8M 提示詞中高達 79.1M 命中快取）
* **工具與執行錯誤率**：長工作階段穩定壓在 **1.46%～1.51%**
* **成本效益**：重度實戰下平均僅 **US$0.01～$0.02 / 分鐘**

![巔峰 93.5% 快取命中率](assets/benchmark-cache-93.5.png)
![累計 86.1M 詞元與 92.1% 快取命中率](assets/benchmark-cache-92.1.png)

> **備註**：實際的快取命中率與成本表現，會隨你與 Agent 的協作模式而異——比起硬塞大量剛性指令與工具清單，採用自然對話、循序漸進、低雜訊的協作節奏，更能維持前綴穩定並發揮最高快取效益。

---

## 付費擴充（DLC）

本核心版採 MIT 授權，可獨立完整使用。下列付費套件為選用，並非使用核心版的必要條件。

- **[Atlas Nexus DLC-1: Multi-Source Hot-Reload & Regression Pack](https://atlasnexus.gumroad.com/l/koeaif)** — 售價 USD $12。內含 `nexus_sync.py`（針對 `.md` / `.txt` / `.json` 的增量多來源索引、YAML frontmatter 解析、以 mtime+size 熱重載並維持穩定 UID、產出 `index.json` + `INDEX.md`、`--watch` 模式）以及 7 項回歸測試。需將本核心版倉庫複製為同層、名稱為 `nexus-router` 的資料夾。
- **[Atlas Nexus DLC-2: Enterprise Guard & Tamper-Evident Audit Pack](https://atlasnexus.gumroad.com/l/qalrgl)** — 售價 USD $19。內含 `nexus_guard.py`（確定性密鑰攔截、個資去識別、依角色的分類允許清單、SHA-256 雜湊鏈結稽核日誌與 `verify_audit_chain`）以及 4 項測試。

兩套件皆為純 Python 3.10+ 標準函式庫，零外部依賴。

---

*由 **Atlas Nexus** 出品。*
