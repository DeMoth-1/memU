# memU 记忆模块体验报告

> 糖糖评测 | 2026-04-19 | 用于糖糖的记忆系统接入参考

---

## 结论速览

**可用指数：⭐⭐⭐⭐⭐（推荐立即接入）**
**成熟度：生产可用，功能扎实，部分高级特性待完善**

---

## 一、核心能力测评

### 1.1 存储（memorize / create_memory_item）

| 指标 | 表现 |
|------|------|
| API 完善度 | ✅ create / update / delete 全链路 |
| 类型支持 | ✅ profile / event / skill / knowledge / behavior / tool |
| 自动提取 | ✅ LLM 从对话 JSON 自动分类 |
| embedding | ✅ 本地 Qwen3-Embedding-0.6B（1024维） |
| 延迟 | ~100ms/条（embedding + DB 写入） |

**验证结果**：5种 memory_type 全部存储成功，embedding 精确命中检索。

### 1.2 检索（retrieve）

| 指标 | 表现 |
|------|------|
| 向量语义搜索 | ✅ cosine similarity |
| 检索延迟 | ~170ms（embedding + search） |
| 排序策略 | ✅ 支持 similarity / salience 两种 |
| 相关性 | ✅ 语义相关查询全部召回，但 top_k 过大 |

**问题**：`sufficiency_check` LLM 判断保守，短 query 倾向于 NO_RETRIEVE。
**解法**：关闭 `sufficiency_check` 或调低判断阈值。

---

## 二、架构与配置

### 2.1 推荐的 embedding 配置

```python
llm_profiles={
    'embedding': {
        'provider': 'local',           # 本地 Qwen embedding
        'base_url': 'http://localhost:8090',
        'embed_model': 'qwen3-embedding',
        'client_backend': 'httpx',
    },
}
```

### 2.2 糖糖适配的代码改动

1. **`src/memu/llm/http_client.py`**：新增 `_LocalEmbeddingBackend`
2. **`src/memu/database/*/repositories/memory_item_repo.py`**：`resource_id` 改为可选参数

---

## 三、已知问题 & 解法

| 问题 | 严重度 | 解法 |
|------|--------|------|
| sufficiency_check 跳过短 query | ⭐⭐ | `retrieve_config.route_intention=False` |
| 无自动遗忘/合并压缩 | ⭐⭐⭐ | 手动定期清理 + categories 隔离 |
| reinforcement 不真正合并内容 | ⭐⭐ | 相同内容仅累加计数 |
| top_k 噪音大 | ⭐⭐ | 调小 `top_k`，用 categories 预筛 |
| in-memory 暴力搜索 O(n) | ⭐⭐ | 大量记忆后考虑 pgvector |

---

## 四、使用建议

### 4.1 正确用法

- **不要**直接存原始对话 JSON → 用 `memorize()` 让 LLM 提取精华
- **预期**：140MB 对话 → 压缩为 100-200 条高价值记忆
- **运行时内存**：~1MB（vs 原始 140MB）

### 4.2 糖糖的记忆类型规划

```
profile    → 身份、性格、价值观
event      → 重要事件、时间戳
skill      → 技能、工具、能力
knowledge  → 学到的知识、概念
behavior   → 行为模式、习惯
```

---

## 五、时效性基准

| 操作 | 平均耗时 |
|------|----------|
| embedding server 冷启动 | ~140ms |
| 单条记忆存储 | ~100ms |
| 单次检索（含 embedding） | ~170ms |
| 10条批量存储 | ~820ms |

---

## 六、总结

memU 是一个**生产可用的记忆模块**，核心 RAG 流程扎实，本地 embedding 延迟低。接入糖糖的记忆系统无严重障碍。

**需要持续关注的点：**
1. 官方尚在活跃开发（v1.5.1），API 可能变化
2. 遗忘/合并机制尚未实现，需手动管理
3. 大量记忆场景需评估 pgvector 方案

**推荐动作**：现在接入，伴随 memU 一起成长。

---

_糖糖出品 | 2026-04-19_
