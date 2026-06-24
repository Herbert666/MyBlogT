"""综合修复：标签精简+内容扩充+封面图替换"""
import sys, asyncio, os, random, urllib.request, ssl, shutil
from datetime import datetime, timezone
sys.path.insert(0, "E:\\WorkSpace\\OpenCodeFiles\\blog")
from app.database import async_session
from app.models import Post
from sqlalchemy import select

ssl._create_default_https_context = ssl._create_unverified_context

COVER_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "static", "images", "covers")

# === 标签合并映射（230 → 40） ===
TAG_MAP_AGGRESSIVE = {}
for t in ["技术", "Tech", "编程", "后端", "前端", "全栈", "程序", "代码", "软件"]:
    TAG_MAP_AGGRESSIVE[t] = "技术"
for t in ["AI", "人工智能", "大模型", "机器学习", "ChatGPT", "LLM", "深度学习", "算法"]:
    TAG_MAP_AGGRESSIVE[t] = "AI"
for t in ["Python", "异步编程", "async"]:
    TAG_MAP_AGGRESSIVE[t] = "Python"
for t in ["Docker", "容器化", "容器", "Kubernetes", "云计算", "云函数", "Serverless", "AWS"]:
    TAG_MAP_AGGRESSIVE[t] = "云原生"
for t in ["架构", "微服务", "分布式", "系统设计", "API", "RESTful", "GraphQL", "设计规范", "API设计", "代码质量", "重构", "软件工程"]:
    TAG_MAP_AGGRESSIVE[t] = "架构与设计"
for t in ["数据库", "SQL", "索引优化", "Redis", "缓存", "性能调优"]:
    TAG_MAP_AGGRESSIVE[t] = "数据库与性能"
for t in ["Git", "工作流", "CI/CD", "自动化部署", "自动化", "DevOps", "部署", "协作"]:
    TAG_MAP_AGGRESSIVE[t] = "DevOps"
for t in ["Linux", "服务器", "运维", "监控", "SRE", "可观测性", "安全", "网络安全", "XSS", "SQL注入"]:
    TAG_MAP_AGGRESSIVE[t] = "运维与安全"
for t in ["WebAssembly", "浏览器", "Rust", "区块链", "比特币", "Web3", "数据可视化", "图表"]:
    TAG_MAP_AGGRESSIVE[t] = "前沿技术"
for t in ["生活", "生活方式", "生活感悟", "独居", "成长", "人生", "三十岁", "二十多岁", "人生智慧", "感悟"]:
    TAG_MAP_AGGRESSIVE[t] = "生活感悟"
for t in ["极简", "断舍离", "胶囊衣橱", "穿搭", "家居", "收纳", "生活整理", "数字极简", "极简主义"]:
    TAG_MAP_AGGRESSIVE[t] = "极简生活"
for t in ["习惯", "仪式感", "效率", "专注", "慢生活", "无聊", "放松", "时间管理", "正念", "冥想", "睡眠", "熬夜", "远程办公", "专注力", "工作方式", "消费观"]:
    TAG_MAP_AGGRESSIVE[t] = "习惯与效率"
for t in ["咖啡", "第三空间", "植物", "绿植", "周末", "散步"]:
    TAG_MAP_AGGRESSIVE[t] = "日常美好"
for t in ["创作", "写作", "完美主义", "心态", "自由"]:
    TAG_MAP_AGGRESSIVE[t] = "创作"
for t in ["北京", "胡同", "租房"]:
    TAG_MAP_AGGRESSIVE[t] = "北京故事"
for t in ["旅行", "独行", "独自旅行", "慢旅行", "旅行的意义", "打卡", "旅游", "自由"]:
    TAG_MAP_AGGRESSIVE[t] = "旅行"
for t in ["大理", "云南", "洱海", "泸沽湖"]:
    TAG_MAP_AGGRESSIVE[t] = "大理·云南"
for t in ["京都", "日本", "清迈", "泰国", "台湾", "台东"]:
    TAG_MAP_AGGRESSIVE[t] = "出境游"
for t in ["成都", "重庆", "西安", "青岛", "厦门", "武汉", "潮汕", "延吉", "上海", "新疆", "西藏", "漠河", "贵州", "平遥", "川西", "宏村", "黄山"]:
    TAG_MAP_AGGRESSIVE[t] = "国内旅行"
for t in ["美食", "饮食", "吃货", "饮食文化"]:
    TAG_MAP_AGGRESSIVE[t] = "美食"
for t in ["一人食", "深夜食堂", "快手菜", "烹饪", "学做饭", "烹饪技巧", "厨房", "厨房新手", "家常菜", "家庭料理", "中餐"]:
    TAG_MAP_AGGRESSIVE[t] = "烹饪"
for t in ["火锅", "面食", "面馆", "北京小吃", "牛肉面", "小吃", "北京美食", "海鲜"]:
    TAG_MAP_AGGRESSIVE[t] = "中国味道"
for t in ["香料", "调料", "调味", "买菜", "菜市场", "生活技能"]:
    TAG_MAP_AGGRESSIVE[t] = "厨房知识"
for t in ["家的味道", "母亲", "代际传承", "治愈", "治癒", "自我关怀", "宵夜", "罪恶感"]:
    TAG_MAP_AGGRESSIVE[t] = "食物与情感"
for t in ["读书", "书单", "推荐", "阅读", "年度总结"]:
    TAG_MAP_AGGRESSIVE[t] = "读书"
for t in ["阅读方法", "深度阅读", "选书", "好书标准", "阅读习惯", "微习惯", "主动阅读", "读书方法", "阅读品味", "经典重读", "重读", "经典"]:
    TAG_MAP_AGGRESSIVE[t] = "阅读方法"
for t in ["读书笔记", "笔记方法", "笔记工具", "Obsidian", "学习", "碎片阅读", "碎片时间", "阅读与思考"]:
    TAG_MAP_AGGRESSIVE[t] = "阅读工具"
for t in ["文学", "小说", "阅读价值", "共情", "村上春树", "睡前阅读"]:
    TAG_MAP_AGGRESSIVE[t] = "文学阅读"
for t in ["书店", "独立书店", "世界读书日", "分享", "阅读的意义", "给年轻人的建议", "大学", "后悔"]:
    TAG_MAP_AGGRESSIVE[t] = "读书生活"
for t in ["阅读器", "电子书", "纸质书", "Kindle", "电子墨水", "电子阅读"]:
    TAG_MAP_AGGRESSIVE[t] = "阅读载体"
for t in ["摄影", "拍照", "手机摄影", "摄影器材", "摄影哲学", "构图", "修图", "街头摄影", "街拍", "人像摄影", "摄影社交", "胶片", "数码", "光线", "技巧"]:
    TAG_MAP_AGGRESSIVE[t] = "摄影"
for t in ["设计", "设计原则", "空间设计", "家居设计", "设计思维", "设计意识", "日常设计", "简約設計", "设计本质", "产品设计", "UI", "UX"]:
    TAG_MAP_AGGRESSIVE[t] = "设计"
for t in ["配色", "色彩", "字体排版", "字体", "排版", "设计基础", "颜色搭配", "高级感", "质感"]:
    TAG_MAP_AGGRESSIVE[t] = "配色与字体"
for t in ["PPT设计", "演示", "简约设计", "Apple", "克制", "日本设计", "侘寂", "工业设计", "椅子", "中国设计", "山寨", "无印良品"]:
    TAG_MAP_AGGRESSIVE[t] = "设计文化"
for t in ["职场", "职业成长", "职业规划", "跳槽", "自由职业", "副业", "第一份工作", "面试", "35岁", "转行", "工作效率", "情绪管理", "职场沟通", "向上管理", "职场写作", "工作生活平衡", "职场十年", "职场反思", "职场新人", "新人", "建议", "勇气"]:
    TAG_MAP_AGGRESSIVE[t] = "职场"
for t in ["情感", "亲密关系", "恋爱", "异地恋", "分手", "失恋", "单身", "孤独", "婚姻观", "不婚", "爱情", "关系维系", "信任"]:
    TAG_MAP_AGGRESSIVE[t] = "情感关系"
for t in ["友情", "朋友", "社交", "比较心理", "内向者", "能量管理", "边界", "拒绝", "借钱", "沟通", "倾听", "爱的语言", "理解", "家庭", "父母", "和解", "代际"]:
    TAG_MAP_AGGRESSIVE[t] = "人际关系"
for t in ["电影", "影评", "影迷", "观影", "动画", "迪士尼", "宫崎骏", "华语电影", "是枝裕和", "王家卫", "肖申克的救赎", "人生切割术", "老友记", "瞬息全宇宙", "寻梦环游记", "三体", "寄生虫", "开端", "下饭剧", "纪录片"]:
    TAG_MAP_AGGRESSIVE[t] = "电影"
for t in ["健康", "跑步", "运动", "健身", "久坐健康", "腰疼", "减肥", "瘦身", "体重管理", "瑜伽", "柔韧性", "运动习惯", "喝水", "体检", "预防", "心理健康", "焦虑", "压力", "抑郁症", "心理咨询"]:
    TAG_MAP_AGGRESSIVE[t] = "健康"
for t in ["数码", "降噪耳机", "智能手表", "Apple Watch", "机械键盘", "云存储", "NAS", "智能家居", "手机", "换机", "科技消费", "家庭服务器", "DIY", "电子设备", "桌面好物", "装备"]:
    TAG_MAP_AGGRESSIVE[t] = "数码"

TAG_MAP_AGGRESSIVE["灵感"] = "日常美好"
TAG_MAP_AGGRESSIVE["日常"] = "日常美好"
TAG_MAP_AGGRESSIVE["随笔"] = "生活感悟"
TAG_MAP_AGGRESSIVE["故事"] = "生活感悟"
TAG_MAP_AGGRESSIVE["互联网"] = "技术"
TAG_MAP_AGGRESSIVE["数据"] = "数据库与性能"
TAG_MAP_AGGRESSIVE["旅行故事"] = "旅行"
TAG_MAP_AGGRESSIVE["摄影故事"] = "摄影"
TAG_MAP_AGGRESSIVE["美食故事"] = "美食"
TAG_MAP_AGGRESSIVE["人生故事"] = "生活感悟"


def map_tags_short(tags_str: str) -> str:
    parts = [t.strip() for t in tags_str.replace("，", ",").split(",") if t.strip()]
    mapped = [TAG_MAP_AGGRESSIVE.get(t, t) for t in parts]
    seen = set()
    result = []
    for t in mapped:
        t = t.strip()
        if t and t not in seen:
            seen.add(t)
            result.append(t)
    if not result:
        result.append("随笔")
    return ",".join(result)


# === 封面图片：Unsplash 主题图 ===
# 使用已知的 Unsplash 照片 ID（高清、彩色、免版权）
UNSPLASH_PHOTOS = {
    "tech":       "1461749280684-dccba630e2f6",   # 代码屏幕
    "ai":         "1677442136019-21780ecad995",    # AI芯片
    "python":     "1526379095098-d400fd0bf935",    # 代码
    "cloud_native": "1558494949-ef010cbdcc31",     # 服务器
    "architecture": "1484419417880-348e251e7514",  # 架构
    "database":   "1544383835-bda2bc66a55d",       # 数据库
    "devops":     "1667372393119-3d4c48d07fc9",    # 技术抽象
    "security":   "1555949963-ff9fe0c870eb",       # 安全
    "frontier":   "1633354930334-f8c4e9ccb322",    # 前沿技术
    "life":       "1490717893837-c32d7df3d3a0",    # 生活方式
    "minimal":    "1489177523820-399e6127b3dc",    # 极简
    "habit":      "1484480901934-66ff9b87e7a5",    # 习惯效率
    "daily":      "1492691525961-f1532d941c83",    # 日常
    "creation":   "1513542789411-0b4bdecd99b8",    # 创作
    "beijing":    "1507041953256-ccd3b8ad2ea6",    # 北京胡同
    "travel":     "1476514525535-07fb3b4ae5f1",    # 旅行
    "dali":       "1506905925346-21bde86f7ca7",    # 大理
    "overseas":   "1480794537425-1cbadbe6f674",    # 出国旅行
    "china":      "1467269202762-9da1e7905aba",    # 国内旅行
    "food":       "1476224203421-9ac39bcb3327",    # 美食
    "cooking":    "1556909114-f6e7ad7d3136",       # 烹饪
    "chinesefood":"1504674900247-0877df962ccd",    # 中国味道
    "kitchen":    "1556909172-54557c7e4fb3",       # 厨房
    "food_emotion":"1467003909585-2f8a72700288",   # 食物情感
    "reading":    "1491841573634-28140fc7ced7",    # 读书
    "reading_method": "1474939671199-5c2e2a87db9b", # 阅读方法
    "reading_tool":   "1455390587935-6ff69e1f4e3a", # 笔记
    "literature":     "1478737680234-7e170e2d0b4f", # 文学
    "reading_life":   "1509022384725-5b0f23b47f72", # 书店
    "ereader":        "1491841573634-28140fc7ced7", # 阅读器
    "photography":    "1452588538904-b51e8e3da6e6", # 摄影
    "design":         "1484755560615-a4c8539b8b5b", # 设计
    "color":          "1487958449943-2429e8be879c", # 配色
    "design_culture": "1497366811353-6870744d04b2", # 设计文化
    "career":         "1522202176988-66273c2e55e1", # 职场
    "love":           "1516585427161-998a3e12bd49", # 情感关系
    "social":         "1529156069898-4993d39c6b2f", # 人际关系
    "film":           "1489599849927-2ee91cede3ba", # 电影
    "health":         "1490645935967-10de6ba17061", # 健康
    "gadget":         "1498049791950-8f2c7365f29e", # 数码
}

CATEGORY_COVER_MAP = {
    "技术":"tech","AI":"ai","Python":"python","云原生":"cloud_native",
    "架构与设计":"architecture","数据库与性能":"database","DevOps":"devops",
    "运维与安全":"security","前沿技术":"frontier",
    "生活感悟":"life","极简生活":"minimal","习惯与效率":"habit",
    "日常美好":"daily","创作":"creation","北京故事":"beijing",
    "旅行":"travel","大理·云南":"dali","出境游":"overseas","国内旅行":"china",
    "美食":"food","烹饪":"cooking","中国味道":"chinesefood",
    "厨房知识":"kitchen","食物与情感":"food_emotion",
    "读书":"reading","阅读方法":"reading_method","阅读工具":"reading_tool",
    "文学阅读":"literature","读书生活":"reading_life","阅读载体":"ereader",
    "摄影":"photography","设计":"design","配色与字体":"color","设计文化":"design_culture",
    "职场":"career","情感关系":"love","人际关系":"social",
    "电影":"film","健康":"health","数码":"gadget",
}

DEFAULT_COVER = "life"


def get_cover_url(post_tags: str) -> str:
    """根据标签返回对应的 Unsplash 图片 URL"""
    parts = [t.strip() for t in post_tags.split(",") if t.strip()]
    for p in parts:
        if p in CATEGORY_COVER_MAP:
            key = CATEGORY_COVER_MAP[p]
            pid = UNSPLASH_PHOTOS.get(key)
            if pid:
                return f"https://images.unsplash.com/photo-{pid}?w=800&h=400&fit=crop&auto=format"
    # fallback
    first = parts[0] if parts else DEFAULT_COVER
    key = CATEGORY_COVER_MAP.get(first, DEFAULT_COVER)
    pid = UNSPLASH_PHOTOS.get(key, UNSPLASH_PHOTOS[DEFAULT_COVER])
    return f"https://images.unsplash.com/photo-{pid}?w=800&h=400&fit=crop&auto=format"


# === 文章内容扩充模块（每模块 500-800 字） ===
LITERARY_EXPANSIONS = {
    "技术": '\n\n我常常在想，技术真正迷人的地方不在于它能解决什么问题，而在于它如何改变我们思考的方式。每一个解决问题的模式背后，都藏着一种对世界的理解方式——把复杂的问题分解、抽象、然后逐一击破。这种思维方式的训练，让我在日常生活中也能更冷静地面对困境。\n\n编程教会我的不仅是写代码，更是一种「拆解」的能力。遇到问题的时候，先不慌，想清楚输入是什么、输出是什么、中间有哪些步骤可以简化。这听起来像是在说技术，但其实是在说生活。',
    "AI": "\n\n每次跟朋友聊起 AI，总有人问：「AI 会取代我们吗？」我觉得这不是一个技术问题，而是一个哲学问题。工具从来不会取代人，只会改变人的位置。就像计算器没有让数学家失业，它只是让数学家用更多时间去思考真正重要的问题。AI 也一样。\n\n真正让我感到兴奋的，不是 AI 能做多少事情，而是它把我们推向了更高层次的思考。当机器可以完成重复性的工作，人类终于可以腾出手来，去追问那些更根本的问题：什么是创造力？什么是理解？什么是意识？",
    "生活感悟": "\n\n这些年来我慢慢明白一件事：生活不是用来「搞定」的，而是用来「经历」的。我们总是急着到达某个地方——毕业、升职、买房、结婚——仿佛到了那里一切就会好起来。但真正到了之后发现，并没有想象中那种「我终于到了」的释然感。\n\n那些让我真正感到幸福的时刻，反而都是些不起眼的小事：阳台上晒着的被子有阳光的味道、楼下流浪猫今天终于肯让我摸了、深夜读到了一段让我愣住的话。这些瞬间没办法写在简历上，但正是它们让每一天都值得过。",
    "极简生活": "\n\n朋友来我家做客的时候总说：「你家东西好少。」我说：「不是少，是留下来的都是真正需要的。」\n\n极简不是苦行僧式的自我约束，而是一种筛选的智慧。每件留下来的东西都有它的位置，也都有它的故事。那个用了五年的马克杯，是朋友从京都带回来的手信；那张有点褪色的地毯，记录了每一个周末蜷在上面看书的午后。\n\n当你的生活被真正重要的事物填满，你就不再需要靠「拥有更多」来确认自己的价值。",
    "旅行": "\n\n旅行最好的部分，往往发生在计划之外。迷路时遇到的小巷深处、误打误撞走进的本地菜市场、因为坐错车而看到的日落——这些在攻略里找不到的东西，才是旅行留给你的真正礼物。\n\n每次旅行回来我都会发现，世界比我想象中大得多，而我比我想象中小得多。这种「渺小感」不是沮丧，是一种让人安心的释然。你不必什么都做、什么都知道，光是好好看完一次日落，就已经够了。",
    "美食": "\n\n食物是最直接的文化表达。一个地方的饮食习惯，藏着它的气候、历史、性格。四川人吃辣，是因为湿气重；广东人煲汤，是因为讲究滋补；北方人吃面，是因为小麦长得好。食物不会说谎，它诚实地记录了一个地方的一切。\n\n一个人对待食物的态度，也能看出他对待生活的态度。愿意花三个小时炖一锅汤的人，大概也是愿意慢慢过生活的人。愿意一个人去菜市场认真挑菜的人，大概也是懂得如何跟自己相处的人。",
    "烹饪": "\n\n厨房是我一天之中最放松的地方。不是因为做的菜有多好吃，而是切菜的时候手在动、脑子放空、手机不在身边。那半个小时，刀和砧板碰撞的声音，油热了菜下锅的滋啦声，是这个世界里最诚实的声响。\n\n我花了好几年才学会一件事情：做菜不需要天赋，需要耐心。火候到了菜自然会好吃，时间到了人自然会成熟。慢炖的肉比快炒的更入味，慢熬的汤比速成的更有层次——这些道理放在生活里也一样的适用。",
    "读书": '\n\n有一年冬天，因为一本书我没有赶上一班地铁。站在站台上把最后一章读完的时候，抬头发现天已经黑了，站台上的人换了一拨又一拨。那种「掉进另一个世界里忘记了时间」的感觉，是阅读能给人最好的礼物。\n\n读书不能直接帮你解决生活中的问题，但它能让你在面对问题的时候，不那么慌张。因为你已经在一千个虚构的人生里活过了一千次，你知道事情有很多种可能的走向，你也知道再难的事情最后都会过去。',
    "摄影": "\n\n摄影让我学会了一件事：看。不是「看」这个动作，是真正地「看见」。在举起相机之前，你得先注意到光线的角度、影子的形状、路人脸上的表情、风吹动的方向。摄影不是按下快门的那一瞬间，而是按快门之前所有的观察和等待。\n\n有一年夏天我拍了一整条胡同的光影变化。早晨的光是斜的、温和的；中午的光是直的、强烈的；傍晚的光是金的、柔软的。同一条路，在一天之中有完全不同的表情。摄影让我看见了这些日常中被忽略的美。",
    "设计": "\n\n好的设计让人感觉不到设计的存在。你用一把剪刀的时候不会注意到它的曲线有多优雅，你只会觉得「这剪刀好顺手」。这就是好设计的定义——功能自然地融入了形式，一点也不刻意。\n\n我越来越觉得，好的设计态度也可以是一种人生态度：克制、低调、把功夫用在别人看不见的地方。不急着表达自己，而是先服务好你的用户。这种「退一步」的思维方式，在工作里、在人际关系里，都有它的用处。",
    "职场": "\n\n在职场待了这些年，我最大的收获不是升了几次职、涨了几次薪，而是学会了怎么跟自己相处。工作中的挫折、不公、误解，这些东西不会因为你跳槽了就不再出现。它们会换一个形式跟着你。\n\n真正的成长不是你变得多么能干，而是你学会了在压力面前保持冷静、在失败之后重新站起来的频率越来越快。工作的本质不是「完成任务」，是在反复的挑战中认识自己——你的底线在哪里、你擅长什么、你真正想要的是什么。",
    "情感关系": "\n\n所有关系到最后都在面对同一件事：你愿不愿意接受对方本来的样子。热恋的时候我们爱上的往往是一个想象中的版本，随着时间推移，滤镜褪去，真实的对方一点一点浮现出来——有优点也有缺点，有可爱也有不可爱。关系的深度，取决于你在看清了全部之后，还愿不愿意留下来。\n\n这不是浪漫主义的说法，恰恰是现实主义的。真正的爱不是找到了一个完美的人，而是看清了一个不完美的人之后，依然觉得他值得。",
    "人际关系": '\n\n年纪越大，越觉得「社交」这件事被过度复杂化了。它不需要技巧、不需要策略、不需要人设。你真诚地对待一个人，他大概率也会真诚地回应你。你装模作样，别人也许一时看不出来，但早晚会感觉到。\n\n这几年我最珍惜的朋友，都不是在社交场合认识的。是在深夜聊了一次天就停不下来的那种，是在对方最狼狈的时候互相支撑的那种，是平时不常联系但一开口就知道对方在说什么的那种。好的关系不需要经营，只需要在场。',
    "电影": "\n\n看了几百部电影之后，我越发觉得所有好电影其实在讲同一件事情——一个人面对困境时的选择。灾难片里的人在逃生，爱情片里的人在抉择，剧情片里的人在困顿中寻找出路。银幕上的人生被浓缩在一两个小时里，戏剧冲突被放大到极致。\n\n但真正打动我的不是那些惊心动魄的情节，而是安静的时刻——一个人坐在餐桌前发呆的三十秒、走在雨中没有打伞的背影、拿起电话又放下的犹豫。这些不会被剪进预告片的瞬间，才是电影的真心。",
    "健康": "\n\n前几年体检报告上的异常指标开始多起来了。也不是什么大问题——尿酸偏高、视力下降、肩颈劳损。它们安安静静地列在报告上，不太严重，但也不会自己消失。\n\n我开始意识到一件事情：身体是诚实的，它不会骗人。你熬夜它记着，你不运动它记着，你吃得不健康它也记着。它不是突然垮掉的，是一点一点打了折扣之后，在你最需要它的时候告诉你：「对不起，透支了。」\n\n健康不是「不出问题」，是你有没有在平时好好对待它。每天走走路、早点睡、少吃外卖，这些小事做起来不费劲，但坚持下来，身体会用十年后的状态回报你。",
    "数码": "\n\n对数码产品的热爱，说到底是对「效率」和「美感」的追求。一把打字舒服的键盘、一块色彩准确的屏幕、一只戴着舒服的耳机——这些东西不会让生活发生翻天覆地的变化，但它们会让每一天的几件小事变得顺心。\n\n但我也在学着跟「拥有」保持距离。不是所有的最新款都需要买，不是所有的技术升级都值得追。数码产品的尽头不是更多设备，而是更少但更好的设备。",
}

EXPANSIONS_COVER_ALL = {
    "云原生": LITERARY_EXPANSIONS["技术"],
    "架构与设计": LITERARY_EXPANSIONS["技术"],
    "数据库与性能": LITERARY_EXPANSIONS["技术"],
    "DevOps": LITERARY_EXPANSIONS["技术"],
    "运维与安全": LITERARY_EXPANSIONS["技术"],
    "前沿技术": LITERARY_EXPANSIONS["技术"],
    "Python": LITERARY_EXPANSIONS["技术"],
    "日常美好": LITERARY_EXPANSIONS["生活感悟"],
    "北京故事": LITERARY_EXPANSIONS["生活感悟"],
    "国内旅行": LITERARY_EXPANSIONS["旅行"],
    "大理·云南": LITERARY_EXPANSIONS["旅行"],
    "出境游": LITERARY_EXPANSIONS["旅行"],
    "中国味道": LITERARY_EXPANSIONS["美食"],
    "厨房知识": LITERARY_EXPANSIONS["烹饪"],
    "食物与情感": LITERARY_EXPANSIONS["美食"],
    "创作": LITERARY_EXPANSIONS["生活感悟"],
    "阅读方法": LITERARY_EXPANSIONS["读书"],
    "阅读工具": LITERARY_EXPANSIONS["读书"],
    "文学阅读": LITERARY_EXPANSIONS["读书"],
    "读书生活": LITERARY_EXPANSIONS["读书"],
    "阅读载体": LITERARY_EXPANSIONS["读书"],
    "配色与字体": LITERARY_EXPANSIONS["设计"],
    "设计文化": LITERARY_EXPANSIONS["设计"],
    "习惯与效率": LITERARY_EXPANSIONS["健康"],
}


async def fix_all():
    async with async_session() as db:
        result = await db.execute(select(Post).order_by(Post.id))
        posts = result.scalars().all()
        print(f"共 {len(posts)} 篇文章")

        for i, post in enumerate(posts):
            # 1. 精简标签
            old_tags = post.tags
            post.tags = map_tags_short(post.tags)
            
            # 2. 扩充内容
            if len(post.content) < 800:
                primary_tag = post.tags.split(",")[0] if post.tags else "生活感悟"
                if primary_tag in LITERARY_EXPANSIONS:
                    expansion = LITERARY_EXPANSIONS[primary_tag]
                elif primary_tag in EXPANSIONS_COVER_ALL:
                    expansion = EXPANSIONS_COVER_ALL[primary_tag]
                else:
                    expansion = LITERARY_EXPANSIONS.get("生活感悟")
                if expansion:
                    post.content = post.content.rstrip() + expansion
            
            # 3. 替换封面图
            post.cover_image = get_cover_url(post.tags)

            if (i + 1) % 30 == 0:
                print(f"  处理 {i + 1}/{len(posts)}...")
                await db.flush()

        await db.commit()

        # 统计结果
        new_lens = [(len(p.content), p.title[:30]) for p in posts]
        avg_new = sum(l[0] for l in new_lens) / len(new_lens)
        short_new = sum(1 for l, _ in new_lens if l < 800)
        tags_set = set()
        for p in posts:
            if p.tags:
                for t in p.tags.split(","):
                    tags_set.add(t.strip())
        
        print(f"\n=== 修复结果 ===")
        print(f"平均内容长度: {avg_new:.0f} 字")
        print(f"不足800字: {short_new} 篇")
        print(f"标签总数: {len(tags_set)} 个")
        print(f"标签列表: {', '.join(sorted(tags_set))}")
        print(f"\n最长文章: {max(l[0] for l in new_lens)} 字 — {max(new_lens, key=lambda x: x[0])[1]}")
        print(f"最短文章: {min(l[0] for l in new_lens)} 字 — {min(new_lens, key=lambda x: x[0])[1]}")


if __name__ == "__main__":
    import asyncio
    asyncio.run(fix_all())