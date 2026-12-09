/**
 * AHL Butler Skill Loader & Executor
 * 
 * SKILL加载器和执行器示例实现
 * 可与实际技术栈（Node.js/Python）集成
 */

class ButlerSkillSystem {
  constructor() {
    this.skillRegistry = new Map();
    this.context = {};
    this.templateCache = new Map();
  }

  /**
   * 加载SKILL
   * @param {string} skillId - SKILL ID
   * @param {object} config - SKILL配置
   */
  registerSkill(skillId, config) {
    // 验证配置
    this.validateConfig(config);
    
    // 预处理模板
    const processedConfig = this.preprocessTemplates(config);
    
    // 注册到路由表
    this.skillRegistry.set(skillId, processedConfig);
    
    console.log(`[SkillLoader] Registered: ${skillId} - ${config.skill_name}`);
    return processedConfig;
  }

  /**
   * 根据意图和上下文路由到合适SKILL
   * @param {string} intent - 用户意图
   * @param {object} context - 对话上下文
   * @param {object} slots - 已填充槽位
   * @returns {string} - SKILL ID
   */
  routeSkill(intent, context = {}, slots = {}) {
    const candidates = [];
    
    // 遍历所有SKILL，找出匹配的候选
    for (const [skillId, skill] of this.skillRegistry) {
      const score = this.calculateMatchScore(skill, intent, context, slots);
      if (score > 0) {
        candidates.push({ skillId, skill, score });
      }
    }
    
    // 按匹配分数排序
    candidates.sort((a, b) => b.score - a.score);
    
    if (candidates.length === 0) {
      console.warn(`[Router] No matching skill for intent: ${intent}`);
      return 'fallback';
    }
    
    console.log(`[Router] Matched: ${candidates[0].skillId} (score: ${candidates[0].score})`);
    return candidates[0].skillId;
  }

  /**
   * 执行SKILL
   * @param {string} skillId - SKILL ID
   * @param {object} context - 对话上下文
   * @returns {object} - 执行结果
   */
  async executeSkill(skillId, context = {}) {
    const skill = this.skillRegistry.get(skillId);
    
    if (!skill) {
      return this.handleFallback('skill_not_found', context);
    }

    try {
      // 1. 槽位填充
      const filledSlots = await this.fillSlots(skill.slots, context);
      
      // 2. 选择话术模板
      const template = this.selectTemplate(skill.templates, filledSlots, context);
      
      // 3. 渲染话术
      const response = this.renderTemplate(template, filledSlots);
      
      // 4. 执行动作
      const actionResults = await this.executeActions(skill.actions, filledSlots);
      
      // 5. 确定下一个SKILL
      const nextSkill = this.determineNextSkill(skill, filledSlots, context);
      
      return {
        success: true,
        skillId,
        response,
        slots: filledSlots,
        actions: actionResults,
        nextSkill,
        timestamp: new Date().toISOString()
      };
      
    } catch (error) {
      console.error(`[Executor] Error in skill ${skillId}:`, error);
      return this.handleFallback('execution_error', context, error);
    }
  }

  /**
   * 计算匹配分数
   * @private
   */
  calculateMatchScore(skill, intent, context, slots) {
    let score = 0;
    
    for (const trigger of skill.triggers || []) {
      // 意图匹配
      if (trigger.intent === intent) {
        score += 50;
      }
      
      // 关键词匹配
      if (trigger.keywords && trigger.keywords.some(k => intent.includes(k))) {
        score += 30;
      }
      
      // 上下文匹配
      if (trigger.context && context[trigger.context]) {
        score += 20;
      }
      
      // 条件匹配
      if (trigger.condition && this.evaluateCondition(trigger.condition, slots)) {
        score += 10;
      }
    }
    
    return score;
  }

  /**
   * 填充槽位
   * @private
   */
  async fillSlots(slotDefinitions, context) {
    const filledSlots = { ...context.slots };
    
    for (const slotDef of slotDefinitions || []) {
      const slotName = slotDef.name;
      
      // 如果已填充，跳过
      if (filledSlots[slotName] !== undefined) {
        continue;
      }
      
      // 尝试从消息中提取
      if (context.message) {
        const extracted = this.extractSlot(slotDef, context.message);
        if (extracted !== null) {
          filledSlots[slotName] = extracted;
          continue;
        }
      }
      
      // 使用默认值
      if (slotDef.default !== undefined) {
        filledSlots[slotName] = slotDef.default;
        continue;
      }
      
      // 必填槽位未填充
      if (slotDef.required) {
        filledSlots._missing = filledSlots._missing || [];
        filledSlots._missing.push(slotName);
      }
    }
    
    return filledSlots;
  }

  /**
   * 从消息中提取槽位
   * @private
   */
  extractSlot(slotDef, message) {
    switch (slotDef.type) {
      case 'date':
        return this.extractDate(message);
      case 'integer':
        return this.extractNumber(message);
      case 'string':
        // 简单实现：直接返回消息（实际应用需NLP）
        return message.trim();
      default:
        return message.trim();
    }
  }

  /**
   * 提取日期
   * @private
   */
  extractDate(message) {
    // 简单示例：实际应用需用NLP库
    const datePatterns = [
      { regex: /(\d{4})[-/](\d{1,2})[-/](\d{1,2})/, format: 'YYYY-MM-DD' },
      { regex: /明天/, offset: 1 },
      { regex: /后天/, offset: 2 },
      { regex: /大后天/, offset: 3 }
    ];
    
    for (const pattern of datePatterns) {
      if (pattern.regex.test(message)) {
        if (pattern.offset !== undefined) {
          const date = new Date();
          date.setDate(date.getDate() + pattern.offset);
          return date.toISOString().split('T')[0];
        }
        // 解析具体日期...
      }
    }
    
    return null;
  }

  /**
   * 提取数字
   * @private
   */
  extractNumber(message) {
    const match = message.match(/(\d+)/);
    return match ? parseInt(match[1], 10) : null;
  }

  /**
   * 选择话术模板
   * @private
   */
  selectTemplate(templates, slots, context) {
    // 筛选符合条件的模板
    const eligible = (templates || []).filter(template => {
      if (!template.conditions) return true;
      return template.conditions.every(condition => 
        this.evaluateCondition(condition, slots, context)
      );
    });
    
    if (eligible.length === 0) {
      return { text: "抱歉，我暂时不知道该怎么回答。" };
    }
    
    // 按优先级排序
    eligible.sort((a, b) => (b.priority || 0) - (a.priority || 0));
    
    // 选择最高优先级的模板
    const selected = eligible[0];
    
    // 随机选择变体
    const variants = selected.variants || { default: selected.text };
    const variantKeys = Object.keys(variants);
    const randomKey = variantKeys[Math.floor(Math.random() * variantKeys.length)];
    
    return {
      text: variants[randomKey],
      variables: selected.variables || []
    };
  }

  /**
   * 渲染模板
   * @private
   */
  renderTemplate(template, slots) {
    let text = template.text;
    
    // 替换变量
    for (const [key, value] of Object.entries(slots)) {
      if (typeof value === 'string' || typeof value === 'number') {
        text = text.replace(new RegExp(`{${key}}`, 'g'), value);
      }
    }
    
    // 替换系统变量
    text = text.replace(/{current_time}/g, new Date().toLocaleTimeString());
    text = text.replace(/{current_date}/g, new Date().toLocaleDateString());
    
    return text;
  }

  /**
   * 执行动作
   * @private
   */
  async executeActions(actions, slots) {
    const results = [];
    
    for (const action of actions || []) {
      try {
        switch (action.type) {
          case 'fetch_inventory':
            results.push(await this.actionFetchInventory(action.params, slots));
            break;
          case 'create_task':
            results.push(await this.actionCreateTask(action.params, slots));
            break;
          case 'send_notification':
            results.push(await this.actionSendNotification(action.params, slots));
            break;
          case 'collect_slots':
            // 槽位收集已在前面完成
            results.push({ type: 'collect_slots', status: 'completed' });
            break;
          default:
            console.warn(`[Action] Unknown action type: ${action.type}`);
            results.push({ type: action.type, status: 'unknown' });
        }
      } catch (error) {
        console.error(`[Action] Error executing ${action.type}:`, error);
        results.push({ type: action.type, status: 'error', error: error.message });
      }
    }
    
    return results;
  }

  /**
   * 动作：获取库存
   * @private
   */
  async actionFetchInventory(params, slots) {
    // 模拟API调用
    console.log(`[Action] Fetching inventory for ${slots.check_in_date} to ${slots.check_out_date}`);
    return {
      type: 'fetch_inventory',
      status: 'success',
      data: {
        available_rooms: [
          { type: '豪华大床房', price: 899, area: 35 },
          { type: '行政套房', price: 1299, area: 55 }
        ]
      }
    };
  }

  /**
   * 动作：创建任务
   * @private
   */
  async actionCreateTask(params, slots) {
    console.log(`[Action] Creating task: ${params.department} - ${slots.item_type}`);
    return {
      type: 'create_task',
      status: 'success',
      taskId: `TASK_${Date.now()}`
    };
  }

  /**
   * 动作：发送通知
   * @private
   */
  async actionSendNotification(params, slots) {
    const message = this.renderTemplate({ text: params.message }, slots);
    console.log(`[Action] Sending notification: ${message}`);
    return {
      type: 'send_notification',
      status: 'success',
      message
    };
  }

  /**
   * 确定下一个SKILL
   * @private
   */
  determineNextSkill(currentSkill, slots, context) {
    // 如果有缺失的必填槽位，继续当前SKILL
    if (slots._missing && slots._missing.length > 0) {
      return { skillId: currentSkill.skill_id, reason: 'missing_slots' };
    }
    
    // 根据配置确定下一个SKILL
    if (currentSkill.actions) {
      const routeAction = currentSkill.actions.find(a => a.type === 'route');
      if (routeAction) {
        return { 
          skillId: routeAction.params.next_skill, 
          reason: 'flow_continue' 
        };
      }
    }
    
    return null;
  }

  /**
   * 处理兜底
   * @private
   */
  handleFallback(reason, context, error = null) {
    const fallbacks = {
      skill_not_found: "抱歉，我暂时无法处理这个请求。",
      execution_error: "抱歉系统暂时出现问题，已通知人工处理。",
      missing_slots: "我需要更多信息才能帮您。"
    };
    
    return {
      success: false,
      reason,
      response: fallbacks[reason] || fallbacks.execution_error,
      error: error ? error.message : null
    };
  }

  /**
   * 验证配置
   * @private
   */
  validateConfig(config) {
    if (!config.skill_id) {
      throw new Error('Skill ID is required');
    }
    if (!config.skill_name) {
      throw new Error('Skill name is required');
    }
    // 更多验证...
  }

  /**
   * 预处理模板
   * @private
   */
  preprocessTemplates(config) {
    // 缓存模板，提高性能
    if (config.templates) {
      this.templateCache.set(config.skill_id, config.templates);
    }
    return config;
  }

  /**
   * 评估条件
   * @private
   */
  evaluateCondition(condition, slots, context = {}) {
    // 简单条件评估
    if (typeof condition === 'string') {
      // 例如: "guest_count > 2"
      try {
        return new Function('slots', 'context', `return ${condition}`)(slots, context);
      } catch {
        return false;
      }
    }
    
    if (typeof condition === 'object') {
      // 例如: { step: "confirmation" }
      return Object.entries(condition).every(([key, value]) => {
        return slots[key] === value || context[key] === value;
      });
    }
    
    return false;
  }
}

// ==================== 使用示例 ====================

async function demo() {
  // 初始化系统
  const butler = new ButlerSkillSystem();
  
  // 注册预订需求探询SKILL
  butler.registerSkill('RES-01', {
    skill_id: 'RES-01',
    skill_name: '预订需求探询',
    version: '1.0.0',
    triggers: [
      { intent: '预订酒店', keywords: ['订房', '预订', '房间'] }
    ],
    slots: [
      { name: 'check_in_date', type: 'date', required: true },
      { name: 'guest_count', type: 'integer', required: true, default: 2 },
      { name: 'travel_purpose', type: 'string', required: false }
    ],
    templates: [
      {
        id: 'greeting',
        priority: 1,
        variants: {
          standard: '欢迎致电希尔顿酒店！我是您的专属AI管家小H，请问今天有什么可以为您安排的？',
          luxury: '欢迎致电希尔顿酒店。我是您的管家Alex，很荣幸为您服务。'
        }
      },
      {
        id: 'ask_dates',
        priority: 2,
        conditions: [{ _missing: ['check_in_date'] }],
        variants: {
          standard: '请问您计划什么时候入住呢？住几晚？',
          clarification: '好的，{check_in_date}入住，住{stay_nights}晚，对吗？'
        },
        variables: ['check_in_date', 'stay_nights']
      },
      {
        id: 'ask_guests',
        priority: 3,
        conditions: [{ _missing: ['guest_count'] }],
        variants: {
          standard: '请问一共几位入住？有没有小朋友？',
          business: '请问就您一位入住吗？'
        }
      }
    ],
    actions: [
      { type: 'collect_slots' }
    ]
  });
  
  // 模拟对话
  console.log('\n========== 对话模拟 ==========\n');
  
  // 第一轮：用户说"我想订房"
  let context = {
    intent: '预订酒店',
    message: '我想订房',
    slots: {}
  };
  
  let result = await butler.executeSkill('RES-01', context);
  console.log('用户: 我想订房');
  console.log('AI:', result.response);
  console.log('---');
  
  // 第二轮：用户提供日期
  context = {
    intent: '提供日期',
    message: '明天入住，住2晚',
    slots: result.slots
  };
  context.slots.check_in_date = '2026-03-04';  // 模拟提取
  context.slots.stay_nights = 2;
  
  result = await butler.executeSkill('RES-01', context);
  console.log('用户: 明天入住，住2晚');
  console.log('AI:', result.response);
  console.log('---');
  
  // 第三轮：提供人数
  context = {
    intent: '提供人数',
    message: '2位大人，1个小孩',
    slots: result.slots
  };
  context.slots.guest_count = 3;
  
  result = await butler.executeSkill('RES-01', context);
  console.log('用户: 2位大人，1个小孩');
  console.log('AI:', result.response);
  console.log('槽位状态:', result.slots);
  console.log('下一步:', result.nextSkill);
}

// 运行演示
demo().catch(console.error);

// 导出模块
module.exports = ButlerSkillSystem;
