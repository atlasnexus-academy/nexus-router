# Atlas Nexus — Nexus-Router（核心版 Core）

[English](README.md) | [繁體中文](README.zh-TW.md) | [简体中文](README.zh-CN.md)

**零依赖、100% 确定性的 AI Agent「扫描深度 2」上下文路由引擎。**

告别把所有规则硬塞进超大系统提示词导致的 Token 爆炸，也告别架设繁重却像抽盲盒的向量数据库 RAG。**Nexus-Router** 采用纯文本 Markdown（完美支持 Git 版本控制）与确定性关键词路由，仅在需要时精准注入对应卡片——让 Prompt Cache 命中率轻松突破 **90%+**，且每一字注入都 100% 可追踪、可测试。

---

## 三层极简架构

1. **第 1 层｜常驻宪法（`POLICY.md`）**：仅放团队红线与核心规范（500 字内），固定于提示词前缀以吃满缓存。
2. **第 2 层｜进行式状态板（`nexus_kb/SPRINT.md` + `WORK_LOG.md`）**：开局自动注入当下进度，搭配只追加不覆写的工作日志，多 Agent 协作不互盖。
3. **第 3 层｜确定性路由引擎（`nexus_router.py`・扫描深度 2）**：
   - 仅扫描「最新一轮用户输入＋上一轮回复」。
   - **英文整字边界防误触**、**自动剥除文件路径**。
   - **单对话去重记忆**＋**单轮张数与字数双重限流**。

---

## 5 分钟快速上手

1. 将 `nexus-router/` 复制进你的项目目录。
2. 按需微调 `nexus_config.json`（目录名称、单轮上限、忽略关键词等）。
3. 在 `nexus_kb/roles/` 或 `nexus_kb/knowledge/` 放入你的 Markdown 卡片，并登记于 `nexus_kb/index.json`。
4. 将 `hooks.json` 挂载至支持 `SessionStart` / `PreInvocation` 的 Agent 运行环境即可启动。
5. 直接运行零依赖交互演示，30 秒亲眼验证 4 项路由与防误触场景：

```bash
python demo.py
```

---

## 实战性能数据（Production Benchmark）

经过长时间、多工具真实对话实测（累计 727 条消息、302 次工具调用、86.1M 总词元）：

* **Prompt 缓存命中率**：**91.5% 一路攀升至 93.5% 巅峰**（85.8M 提示词中高达 79.1M 命中缓存）
* **工具与执行错误率**：长工作阶段稳定压在 **1.46%～1.51%**
* **成本效益**：重度实战下平均仅 **US$0.01～$0.02 / 分钟**

![巅峰 93.5% 缓存命中率](assets/benchmark-cache-93.5.png)
![累计 86.1M 词元与 92.1% 缓存命中率](assets/benchmark-cache-92.1.png)

> **备注**：实际的缓存命中率与成本表现，会随你与 Agent 的协作模式而异——比起硬塞大量刚性指令与工具清单，采用自然对话、循序渐进、低噪声的协作节奏，更能维持前缀稳定并发挥最高缓存效益。

---

## 付费扩展（DLC）

本核心版采用 MIT 许可，可独立完整使用。下列付费套件为可选，并非使用核心版的必要条件。

- **[Atlas Nexus DLC-1: Multi-Source Hot-Reload & Regression Pack](https://atlasnexus.gumroad.com/l/koeaif)** — 售价 USD $12。包含 `nexus_sync.py`（针对 `.md` / `.txt` / `.json` 的增量多来源索引、YAML frontmatter 解析、以 mtime+size 热重载并保持稳定 UID、生成 `index.json` + `INDEX.md`、`--watch` 模式）以及 7 项回归测试。需将本核心版仓库克隆为同级、名称为 `nexus-router` 的目录。
- **[Atlas Nexus DLC-2: Enterprise Guard & Tamper-Evident Audit Pack](https://atlasnexus.gumroad.com/l/qalrgl)** — 售价 USD $19。包含 `nexus_guard.py`（确定性密钥拦截、个人信息脱敏、基于角色的分类允许列表、SHA-256 哈希链审计日志与 `verify_audit_chain`）以及 4 项测试。

两套件均为纯 Python 3.10+ 标准库，零外部依赖。

---

*由 **Atlas Nexus** 出品。*
