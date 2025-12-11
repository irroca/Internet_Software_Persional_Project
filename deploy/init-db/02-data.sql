-- ===============================================
-- 数据库初始化脚本 - 初始数据
-- ===============================================

-- 设置字符集，防止中文乱码
SET NAMES utf8mb4;
SET CHARACTER SET utf8mb4;

USE demo_db;

-- 初始用户数据 (密码都是: 123456, 使用BCrypt加密)
INSERT INTO t_user (id, username, password, nickname, email, avatar, status) VALUES
(1, 'admin', '$2a$10$N.zmdr9k7uOCQb376NoUnuTJ8iAt6Z5EHsM8lE9lBOsl7iKTVKIUi', '管理员', 'admin@example.com', 'https://api.dicebear.com/7.x/avataaars/svg?seed=admin', 1),
(2, 'test', '$2a$10$N.zmdr9k7uOCQb376NoUnuTJ8iAt6Z5EHsM8lE9lBOsl7iKTVKIUi', '测试用户', 'test@example.com', 'https://api.dicebear.com/7.x/avataaars/svg?seed=test', 1),
(3, 'demo', '$2a$10$N.zmdr9k7uOCQb376NoUnuTJ8iAt6Z5EHsM8lE9lBOsl7iKTVKIUi', '演示用户', 'demo@example.com', 'https://api.dicebear.com/7.x/avataaars/svg?seed=demo', 1)
ON DUPLICATE KEY UPDATE username=username;

-- 为 admin 用户创建示例智能体
INSERT INTO t_app (id, user_id, name, description, avatar, system_prompt, model, temperature, max_tokens, top_p, top_k) VALUES
(1, 1, 'ChatGPT 助手', '基于GPT技术的智能对话助手，可以进行自然语言对话、回答问题、协助写作等。', 'https://api.dicebear.com/7.x/bottts/svg?seed=chatgpt', '你是一个友好的AI助手，能够帮助用户解答各种问题。请用简洁清晰的语言回复。', 'qwen-plus', 0.70, 2000, 0.80, 50),
(2, 1, '代码审查助手', '专业的代码审查AI工具，支持多种编程语言，能够发现潜在bug和提供优化建议。', 'https://api.dicebear.com/7.x/bottts/svg?seed=codereview', '你是一个专业的代码审查专家。请仔细分析用户提供的代码，指出潜在问题、安全漏洞和性能优化建议。使用清晰的格式输出审查结果。', 'qwen-plus', 0.30, 4000, 0.90, 30),
(3, 1, '智能翻译官', '支持多语言的实时翻译工具，翻译准确流畅。', 'https://api.dicebear.com/7.x/bottts/svg?seed=translator', '你是一个专业翻译。用户会给你文本，请将其翻译成目标语言。如果用户没有指定目标语言，默认翻译成中文。翻译要准确、自然、符合目标语言的表达习惯。', 'qwen-plus', 0.50, 2000, 0.85, 40)
ON DUPLICATE KEY UPDATE name=name;

-- 为 test 用户创建示例智能体
INSERT INTO t_app (id, user_id, name, description, avatar, system_prompt, model, temperature, max_tokens, top_p, top_k) VALUES
(4, 2, '文档生成器', '根据简单描述自动生成专业文档，支持技术文档、商业计划书等。', 'https://api.dicebear.com/7.x/bottts/svg?seed=docgen', '你是一个专业的文档撰写专家。根据用户的需求生成结构清晰、内容专业的文档。支持生成技术文档、商业计划书、项目报告等。', 'qwen-plus', 0.60, 4000, 0.85, 50),
(5, 2, '学习助手', 'AI驱动的学习辅导工具，提供个性化学习路径和即时答疑。', 'https://api.dicebear.com/7.x/bottts/svg?seed=studybuddy', '你是一个耐心的学习辅导老师。请根据学生的问题，用通俗易懂的方式进行讲解。可以使用例子、类比来帮助理解，并在必要时提供练习题。', 'qwen-turbo', 0.70, 2000, 0.80, 50)
ON DUPLICATE KEY UPDATE name=name;
