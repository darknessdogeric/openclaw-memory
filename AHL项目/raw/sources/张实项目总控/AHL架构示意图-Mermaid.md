```mermaid
graph TB
    subgraph "应用交互层"
        C[消费者端<br/>微信/抖音/小红书]
        M[商家管理端<br/>Dashboard/AI助手]
        D[开发者平台<br/>SKILL市场]
    end

    subgraph "双AGENT智能层"
        LLM[垂直大模型<br/>DeepSeek-V3 + 领域微调]
        
        subgraph "向量匹配引擎"
            VM[相似度计算<br/>匹配率>95%]
        end
        
        subgraph "双AGENT"
            CA[C端AI管家<br/>NLU/多轮对话/偏好学习]
            BA[B端AI运营官<br/>产品向量化/智能定价/自动响应]
        end
    end

    subgraph "AGENT集群层 (9大AGENT)"
        OPS[核心运营<br/>OPS]
        GRW[营销增长<br/>GRW]
        REV[收益管理<br/>REV]
        ENG[工程维保<br/>ENG]
        SEC[安防监控<br/>SEC]
        MICE[宴会销售<br/>MICE]
        FIN[财务风控<br/>FIN]
        HR[人力行政<br/>HR]
        SCM[供应链<br/>SCM]
    end

    subgraph "SKILL集群层 (87个SKILL)"
        OPS_S[智能客服<br/>智能排房<br/>AI质检<br/>预测维护]
        GRW_S[雷达获客<br/>线索评分<br/>AIGC文案]
        REV_S[动态定价<br/>库存优化]
        OTHER[其他78个SKILL...]
    end

    subgraph "数据协议层"
        VDB[向量数据库<br/>Milvus]
        STD[标准向量数据<br/>地理位置/物理属性/设施标签]
        UNSTD[非标向量数据<br/>氛围/主理人/UGC]
        PMS[PMS系统对接]
        OTA[OTA数据同步]
    end

    C -->|自然语言对话| CA
    M -->|运营指令| BA
    D -->|SKILL开发| SKILL集群层

    CA -->|调用| LLM
    BA -->|调用| LLM
    CA -->|需求向量| VM
    BA -->|供给向量| VM
    
    LLM -->|语义增强| VM
    VM -->|向量检索| VDB

    CA -->|调度| AGENT集群层
    BA -->|调度| AGENT集群层

    OPS -->|调用| OPS_S
    GRW -->|调用| GRW_S
    REV -->|调用| REV_S
    ENG -->|调用| OTHER
    SEC -->|调用| OTHER
    MICE -->|调用| OTHER
    FIN -->|调用| OTHER
    HR -->|调用| OTHER
    SCM -->|调用| OTHER

    SKILL集群层 -->|数据读写| VDB
    VDB --> STD
    VDB --> UNSTD
    VDB -->|实时同步| PMS
    VDB -->|数据补充| OTA

    style LLM fill:#e1f5ff,stroke:#01579b,stroke-width:2px
    style CA fill:#fff9c4,stroke:#f57f17,stroke-width:2px
    style BA fill:#fff9c4,stroke:#f57f17,stroke-width:2px
    style VM fill:#c8e6c9,stroke:#2e7d32,stroke-width:2px
    style VDB fill:#f3e5f5,stroke:#7b1fa2,stroke-width:2px
```

## 架构说明

### 核心组件

| 层级 | 组件 | 功能 |
|------|------|------|
| **应用交互层** | 消费者端/商家端/开发者平台 | 多端接入，自然语言交互 |
| **双AGENT智能层** | 垂直大模型 + C端AI管家 + B端AI运营官 + 向量匹配引擎 | 核心智能，精准匹配 |
| **AGENT集群层** | 9大AGENT | 全场景业务覆盖 |
| **SKILL集群层** | 87个SKILL | 可插拔功能模块 |
| **数据协议层** | 向量数据库(Milvus) + PMS/OTA对接 | 数据底座 |

### 核心流程

```
消费者需求(C端AI管家) 
    ↓ 向量化
向量匹配引擎(Milvus) ←→ 垂直大模型(RAG增强)
    ↓ 匹配度>95%
商家供给(B端AI运营官)
    ↓ 调度
AGENT集群(9大AGENT) → SKILL集群(87个SKILL)
    ↓ 数据读写
向量数据库(标准+非标数据)
```

### 技术指标

- **匹配准确率**: >95%
- **响应延迟**: <200ms
- **SKILL数量**: 87个
- **AGENT数量**: 9大AGENT
