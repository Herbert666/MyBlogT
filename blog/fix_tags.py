"""合并精简标签，重新匹配封面图，修复日期"""
import sys, asyncio, random, os, re
from datetime import datetime, timedelta, timezone

sys.path.insert(0, "E:\\WorkSpace\\OpenCodeFiles\\blog")
from app.database import async_session
from app.models import Post
from sqlalchemy import select

COVER_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "static", "images", "covers")
now = datetime.now(timezone.utc)

# === 标签合并映射： 具体标签 → 标准标签 ===
TAG_MAP = {}

# 科技/技术
for t in ["技术", "Tech", "编程", "程序设计", "后端", "前端", "全栈"]:
    TAG_MAP[t] = "技术"
for t in ["AI", "人工智能", "大模型", "机器学习", "Machine Learning", "ChatGPT", "LLM"]:
    TAG_MAP[t] = "AI"
for t in ["Python", "异步编程", "async", "编程技巧"]:
    TAG_MAP[t] = "Python"
for t in ["Docker", "容器化", "容器"]:
    TAG_MAP[t] = "Docker"
for t in ["微服务", "架构", "分布式", "系统设计"]:
    TAG_MAP[t] = "架构"
for t in ["数据库", "索引优化", "SQL", "性能调优"]:
    TAG_MAP[t] = "数据库"
for t in ["Redis", "缓存"]:
    TAG_MAP[t] = "Redis"
for t in ["Git", "工作流", "协作"]:
    TAG_MAP[t] = "Git"
for t in ["Linux", "服务器", "运维", "性能调优"]:
    TAG_MAP[t] = "Linux"
for t in ["CI/CD", "自动化部署", "自动化", "部署", "DevOps"]:
    TAG_MAP[t] = "DevOps"
for t in ["API", "RESTful", "API设计", "GraphQL", "设计规范"]:
    TAG_MAP[t] = "API"
for t in ["网络安全", "XSS", "SQL注入", "安全"]:
    TAG_MAP[t] = "安全"
for t in ["云计算", "Serverless", "云函数", "Kubernetes", "AWS"]:
    TAG_MAP[t] = "云计算"
for t in ["数据可视化", "图表", "数据分析"]:
    TAG_MAP[t] = "数据可视化"
for t in ["WebAssembly", "浏览器", "Rust"]:
    TAG_MAP[t] = "WebAssembly"
for t in ["区块链", "比特币", "Web3"]:
    TAG_MAP[t] = "区块链"
for t in ["监控", "SRE", "可观测性"]:
    TAG_MAP[t] = "可观测性"
for t in ["重构", "代码质量", "软件工程", "编程"]:
    TAG_MAP[t] = "软件工程"
for t in ["代码重构", "编程思想"]:
    TAG_MAP[t] = "代码质量"

# 生活方式
for t in ["生活方式", "生活感悟", "生活"]:
    TAG_MAP[t] = "生活"
for t in ["独居", "一人居"]:
    TAG_MAP[t] = "独居"
for t in ["极简", "极简主义", "断舍离", "生活整理", "家居", "收纳"]:
    TAG_MAP[t] = "极简"
for t in ["仪式感", "习惯", "专注", "效率"]:
    TAG_MAP[t] = "习惯"
for t in ["慢生活", "无聊", "发呆", "放松"]:
    TAG_MAP[t] = "慢生活"
for t in ["第三空间", "咖啡"]:
    TAG_MAP[t] = "咖啡·第三空间"
for t in ["社交媒体", "数字断舍离", "焦虑"]:
    TAG_MAP[t] = "数字极简"
for t in ["时间管理", "消费观"]:
    TAG_MAP[t] = "时间管理"
for t in ["植物", "绿植", "园艺"]:
    TAG_MAP[t] = "植物"
for t in ["穿搭", "胶囊衣橱", "时尚"]:
    TAG_MAP[t] = "胶囊衣橱"
for t in ["睡眠", "熬夜", "失眠"]:
    TAG_MAP[t] = "睡眠"
for t in ["远程办公", "专注力", "工作方式"]:
    TAG_MAP[t] = "远程办公"
for t in ["正念", "活在当下", "冥想", "感悟"]:
    TAG_MAP[t] = "正念"
for t in ["完美主义", "创作", "心态", "写作"]:
    TAG_MAP[t] = "创作"
for t in ["三十岁", "二十多岁", "成长", "礼物", "人生"]:
    TAG_MAP[t] = "成长"
for t in ["成年人的智慧", "边界", "自我保护"]:
    TAG_MAP[t] = "人生智慧"
for t in ["友情", "朋友"]:
    TAG_MAP[t] = "友情"

# 旅行
for t in ["旅行", "独行", "自由", "独自旅行", "旅游"]:
    TAG_MAP[t] = "旅行"
for t in ["大理", "云南", "洱海"]:
    TAG_MAP[t] = "大理"
for t in ["京都", "日本", "安静"]:
    TAG_MAP[t] = "日本旅行"
for t in ["成都", "火锅", "美食之旅"]:
    TAG_MAP[t] = "成都美食"
for t in ["青岛", "海滨", "啤酒", "海鲜"]:
    TAG_MAP[t] = "青岛"
for t in ["重庆", "山城", "3D城市"]:
    TAG_MAP[t] = "重庆"
for t in ["台东", "台湾", "海岸", "慢旅行"]:
    TAG_MAP[t] = "台湾旅行"
for t in ["西安", "古城墙"]:
    TAG_MAP[t] = "西安"
for t in ["新疆", "自然", "辽阔"]:
    TAG_MAP[t] = "新疆"
for t in ["厦门", "鼓浪屿", "春节旅行"]:
    TAG_MAP[t] = "厦门"
for t in ["清迈", "泰国", "出国"]:
    TAG_MAP[t] = "清迈"
for t in ["西藏", "拉萨", "高原"]:
    TAG_MAP[t] = "西藏"
for t in ["潮汕", "牛肉丸"]:
    TAG_MAP[t] = "潮汕"
for t in ["漠河", "北极村", "极北"]:
    TAG_MAP[t] = "漠河"
for t in ["贵州", "苗寨", "民族文化"]:
    TAG_MAP[t] = "贵州"
for t in ["武汉", "过早", "东湖"]:
    TAG_MAP[t] = "武汉"
for t in ["平遥", "古城", "山西"]:
    TAG_MAP[t] = "平遥"
for t in ["川西", "稻城", "自驾"]:
    TAG_MAP[t] = "川西"
for t in ["泸沽湖", "断网"]:
    TAG_MAP[t] = "泸沽湖"
for t in ["延吉", "冷面", "烤串", "短途旅行"]:
    TAG_MAP[t] = "延吉"
for t in ["上海", "骑行", "城市旅行", "梧桐区"]:
    TAG_MAP[t] = "上海"
for t in ["宏村", "黄山", "古村", "徽派建筑"]:
    TAG_MAP[t] = "宏村"
for t in ["青旅", "社交旅行"]:
    TAG_MAP[t] = "青旅"
for t in ["打卡", "旅行的意义", "旅行感悟", "感悟", "世界观", "自我探索"]:
    TAG_MAP[t] = "旅行的意义"
for t in ["北京", "胡同", "生活", "租房", "散步"]:
    TAG_MAP[t] = "北京"
for t in ["周末", "周末活动"]:
    TAG_MAP[t] = "周末"

# 美食
for t in ["美食", "美食推荐", "饮食", "饮食文化", "吃货"]:
    TAG_MAP[t] = "美食"
for t in ["深夜食堂", "一人食", "独居", "快手菜"]:
    TAG_MAP[t] = "一人食"
for t in ["烹饪", "烹饪科学", "厨房", "厨房新手"]:
    TAG_MAP[t] = "烹饪"
for t in ["烹饪技巧", "牛排", "美拉德反应", "火候", "炒青菜", "红烧肉", "糖色"]:
    TAG_MAP[t] = "烹饪技巧"
for t in ["学做饭", "烹饪基础", "厨房必备"]:
    TAG_MAP[t] = "学做饭"
for t in ["面食", "面馆", "北京美食"]:
    TAG_MAP[t] = "面食"
for t in ["北京小吃", "小吃"]:
    TAG_MAP[t] = "北京小吃"
for t in ["火锅", "社交", "美食文化"]:
    TAG_MAP[t] = "火锅"
for t in ["调料", "香料", "调味"]:
    TAG_MAP[t] = "香料"
for t in ["中餐", "家常菜", "家庭料理"]:
    TAG_MAP[t] = "家常菜"
for t in ["买菜", "菜市场", "生活技能"]:
    TAG_MAP[t] = "买菜"
for t in ["母亲", "厨房", "代际传承", "家的味道"]:
    TAG_MAP[t] = "家的味道"
for t in ["自我关怀", "治愈"]:
    TAG_MAP[t] = "治愈系"
for t in ["宵夜", "罪恶感", "宵夜文化"]:
    TAG_MAP[t] = "宵夜"

# 阅读
for t in ["读书", "书单", "推荐", "阅读"]:
    TAG_MAP[t] = "读书"
for t in ["年度总结", "读书总结"]:
    TAG_MAP[t] = "年度总结"
for t in ["纸质书", "电子书", "Kindle", "阅读器"]:
    TAG_MAP[t] = "阅读器"
for t in ["阅读习惯", "微习惯", "读书方法", "主动阅读", "选书"]:
    TAG_MAP[t] = "阅读方法"
for t in ["阅读方法", "阅读品味"]:
    TAG_MAP[t] = "阅读方法"
for t in ["畅销书", "选书"]:
    TAG_MAP[t] = "选书"
for t in ["重读", "经典"]:
    TAG_MAP[t] = "经典重读"
for t in ["世界读书日", "分享"]:
    TAG_MAP[t] = "世界读书日"
for t in ["书店", "独立书店"]:
    TAG_MAP[t] = "书店"
for t in ["读书笔记", "笔记方法", "学习", "笔记工具", "Obsidian"]:
    TAG_MAP[t] = "读书笔记"
for t in ["文学", "小说", "阅读价值", "共情"]:
    TAG_MAP[t] = "文学"
for t in ["村上春树", "自律"]:
    TAG_MAP[t] = "村上春树"
for t in ["深度阅读", "哲学", "学习方法"]:
    TAG_MAP[t] = "深度阅读"
for t in ["大学", "后悔", "建议"]:
    TAG_MAP[t] = "给年轻人的建议"
for t in ["阅读意义", "人生观"]:
    TAG_MAP[t] = "阅读的意义"
for t in ["地铁阅读", "碎片时间", "习惯养成"]:
    TAG_MAP[t] = "碎片阅读"
for t in ["阅读vs视频", "学习方式", "深度思考"]:
    TAG_MAP[t] = "阅读与思考"
for t in ["好书标准", "读书方法"]:
    TAG_MAP[t] = "好书标准"
for t in ["书店", "算法", "偶遇"]:
    TAG_MAP[t] = "书店"
for t in ["阅读", "睡眠", "习惯"]:
    TAG_MAP[t] = "睡前阅读"

# 摄影
for t in ["摄影", "摄影器材", "手机摄影", "拍照"]:
    TAG_MAP[t] = "摄影"
for t in ["手机摄影", "技巧", "构图", "光线", "摄影技巧"]:
    TAG_MAP[t] = "手机摄影"
for t in ["街头摄影", "路人", "人文", "街拍"]:
    TAG_MAP[t] = "街头摄影"
for t in ["单反", "轻量化"]:
    TAG_MAP[t] = "摄影器材"
for t in ["胶片", "数码", "代际"]:
    TAG_MAP[t] = "胶片与数码"
for t in ["摄影哲学", "照片故事", "故事感", "瞬间"]:
    TAG_MAP[t] = "摄影哲学"
for t in ["构图", "三分法", "摄影美学", "创作"]:
    TAG_MAP[t] = "构图"
for t in ["修图", "App推荐", "Snapseed", "VSCO"]:
    TAG_MAP[t] = "修图"
for t in ["人像", "记录", "仪式感", "时间"]:
    TAG_MAP[t] = "人像摄影"
for t in ["社交", "摄影", "文化差异", "社交媒体", "Instagram"]:
    TAG_MAP[t] = "摄影社交"

# 设计
for t in ["设计", "美学", "功能", "产品设计", "UI", "UX"]:
    TAG_MAP[t] = "设计"
for t in ["字体", "排版", "设计基础", "中文字体"]:
    TAG_MAP[t] = "字体排版"
for t in ["配色", "色彩", "设计规则", "颜色搭配"]:
    TAG_MAP[t] = "配色"
for t in ["小户型", "装修", "空间利用", "家居设计"]:
    TAG_MAP[t] = "家居设计"
for t in ["无印良品", "空间设计", "用户体验"]:
    TAG_MAP[t] = "空间设计"
for t in ["留白", "设计原则", "设计哲学"]:
    TAG_MAP[t] = "设计原则"
for t in ["克制", "简约", "Apple"]:
    TAG_MAP[t] = "简约设计"
for t in ["日本设计", "侘寂", "美学", "不完美"]:
    TAG_MAP[t] = "日本设计"
for t in ["中国设计", "山寨", "模仿", "创新"]:
    TAG_MAP[t] = "中国设计"
for t in ["PPT", "演示", "职场"]:
    TAG_MAP[t] = "PPT设计"
for t in ["椅子", "工业设计", "经典"]:
    TAG_MAP[t] = "工业设计"
for t in ["设计意识", "日常设计", "创造力", "设计本质"]:
    TAG_MAP[t] = "设计思维"

# 职场/成长
for t in ["职场", "职场新人", "新人", "建议"]:
    TAG_MAP[t] = "职场"
for t in ["职场成长", "思维方式", "执行与思考"]:
    TAG_MAP[t] = "职业成长"
for t in ["跳槽", "职业规划", "选择", "判断"]:
    TAG_MAP[t] = "跳槽"
for t in ["向上管理", "职场关系", "沟通", "人际关系"]:
    TAG_MAP[t] = "职场沟通"
for t in ["自由职业", "独立", "收入", "经验"]:
    TAG_MAP[t] = "自由职业"
for t in ["副业", "理性"]:
    TAG_MAP[t] = "副业"
for t in ["第一份工作", "新人建议"]:
    TAG_MAP[t] = "第一份工作"
for t in ["面试", "求职", "技巧", "错误"]:
    TAG_MAP[t] = "面试"
for t in ["35岁", "年龄焦虑"]:
    TAG_MAP[t] = "35岁"
for t in ["转行", "职业转型", "方法"]:
    TAG_MAP[t] = "转行"
for t in ["忙碌vs成效", "工作效率", "反思"]:
    TAG_MAP[t] = "工作效率"
for t in ["无力感", "情绪管理", "工作方法"]:
    TAG_MAP[t] = "情绪管理"
for t in ["写作", "职场技能", "清晰表达"]:
    TAG_MAP[t] = "职场写作"
for t in ["工作生活平衡", "动态平衡", "自我管理"]:
    TAG_MAP[t] = "工作生活平衡"
for t in ["后悔", "职场反思", "勇气", "十年"]:
    TAG_MAP[t] = "职场十年"

# 情感/关系
for t in ["友情", "朋友", "社交", "人际关系"]:
    TAG_MAP[t] = "友情"
for t in ["爱情", "亲密关系", "信任", "恋爱", "异地恋", "关系维系"]:
    TAG_MAP[t] = "亲密关系"
for t in ["分手", "失恋", "自我疗愈"]:
    TAG_MAP[t] = "分手"
for t in ["单身", "选择", "自我价值"]:
    TAG_MAP[t] = "单身"
for t in ["孤独", "独居", "这一代人", "情感"]:
    TAG_MAP[t] = "孤独"
for t in ["爱的语言", "沟通", "理解", "倾听"]:
    TAG_MAP[t] = "沟通"
for t in ["父母", "和解", "代际", "理解", "家庭"]:
    TAG_MAP[t] = "家庭"
for t in ["内向", "社交策略", "自我接纳"]:
    TAG_MAP[t] = "内向者"
for t in ["边界", "拒绝", "自我保护"]:
    TAG_MAP[t] = "边界"
for t in ["婚姻观", "不婚", "思考"]:
    TAG_MAP[t] = "婚姻观"
for t in ["比较", "社交焦虑"]:
    TAG_MAP[t] = "比较心理"
for t in ["借", "敌人", "成年", "处理方式"]:
    TAG_MAP[t] = "借钱"
for t in ["失望", "期待", "自我关怀", "情绪"]:
    TAG_MAP[t] = "情绪管理"
for t in ["能量", "社交耗能", "保护自己"]:
    TAG_MAP[t] = "能量管理"
for t in ["心理健康", "心理咨询", "求助"]:
    TAG_MAP[t] = "心理健康"

# 影评/电影
for t in ["电影", "影评", "推荐", "影迷", "观影"]:
    TAG_MAP[t] = "电影"
for t in ["是枝裕和", "日本电影", "家庭"]:
    TAG_MAP[t] = "是枝裕和"
for t in ["肖申克的救赎", "经典", "希望"]:
    TAG_MAP[t] = "肖申克的救赎"
for t in ["人生切割术", "美剧", "科幻", "工作"]:
    TAG_MAP[t] = "人生切割术"
for t in ["纪录片", "真实", "感动"]:
    TAG_MAP[t] = "纪录片"
for t in ["寻梦环游记", "皮克斯", "死亡", "记忆"]:
    TAG_MAP[t] = "寻梦环游记"
for t in ["老友记", "友情", "怀旧"]:
    TAG_MAP[t] = "老友记"
for t in ["瞬息全宇宙", "宇宙", "选择", "人生"]:
    TAG_MAP[t] = "瞬息全宇宙"
for t in ["王家卫", "孤独", "美学", "华语电影"]:
    TAG_MAP[t] = "王家卫"
for t in ["下饭剧", "推荐", "治愈", "休闲"]:
    TAG_MAP[t] = "下饭剧"
for t in ["三体", "科幻", "改编", "原著"]:
    TAG_MAP[t] = "三体"
for t in ["寄生虫", "奉俊昊", "阶层", "韩国电影"]:
    TAG_MAP[t] = "寄生虫"
for t in ["华语电影", "推荐", "被低估", "小众"]:
    TAG_MAP[t] = "华语电影"
for t in ["开端", "无限流", "国产剧"]:
    TAG_MAP[t] = "开端"
for t in ["迪士尼", "宫崎骏", "动画"]:
    TAG_MAP[t] = "动画"
for t in ["电影", "道理", "推荐", "影迷"]:
    TAG_MAP[t] = "电影人生"

# 健康
for t in ["健康", "跑步", "运动", "健身"]:
    TAG_MAP[t] = "健康"
for t in ["跑步", "入门", "新手", "运动"]:
    TAG_MAP[t] = "跑步"
for t in ["腰疼", "久坐", "程序员"]:
    TAG_MAP[t] = "久坐健康"
for t in ["减肥", "不节食", "瘦身", "体重管理"]:
    TAG_MAP[t] = "减肥"
for t in ["心理健康", "焦虑", "情绪", "压力"]:
    TAG_MAP[t] = "心理健康"
for t in ["喝水", "习惯", "脱水"]:
    TAG_MAP[t] = "喝水"
for t in ["体检", "预防"]:
    TAG_MAP[t] = "体检"
for t in ["瑜伽", "柔韧性", "初学者"]:
    TAG_MAP[t] = "瑜伽"
for t in ["抑郁症", "真实经历", "心理健康"]:
    TAG_MAP[t] = "抑郁症"
for t in ["运动习惯", "尝试", "坚持"]:
    TAG_MAP[t] = "运动习惯"

# 数码
for t in ["数码", "桌面好物", "装备"]:
    TAG_MAP[t] = "数码"
for t in ["降噪耳机", "声音敏感", "办公", "专注"]:
    TAG_MAP[t] = "降噪耳机"
for t in ["电子墨水", "Kindle", "阅读器"]:
    TAG_MAP[t] = "电子阅读"
for t in ["智能手表", "Apple Watch", "健康"]:
    TAG_MAP[t] = "智能手表"
for t in ["机械键盘", "打字", "程序员", "入门"]:
    TAG_MAP[t] = "机械键盘"
for t in ["云存储", "网盘", "NAS", "数据安全"]:
    TAG_MAP[t] = "云存储"
for t in ["智能家居", "智能灯", "科技"]:
    TAG_MAP[t] = "智能家居"
for t in ["手机", "换机", "理性消费"]:
    TAG_MAP[t] = "手机"
for t in ["家庭服务器", "旧电脑", "搭建", "DIY"]:
    TAG_MAP[t] = "家庭服务器"
for t in ["科技消费", "理性消费", "成熟", "反思"]:
    TAG_MAP[t] = "科技消费"

# default fallback
DEFAULT_TAG = "随笔"


def map_tags(tags_str: str) -> str:
    """将标签映射到标准标签集，去重"""
    parts = [t.strip() for t in tags_str.replace("，", ",").split(",") if t.strip()]
    mapped = [TAG_MAP.get(t, t) for t in parts]
    # 去重并排序
    seen = set()
    result = []
    for t in mapped:
        if t and t not in seen:
            seen.add(t)
            result.append(t)
    if not result:
        result.append(DEFAULT_TAG)
    return ",".join(result)


async def fix_posts():
    async with async_session() as db:
        result = await db.execute(select(Post).order_by(Post.id))
        posts = result.scalars().all()
        print(f"共 {len(posts)} 篇文章")

        # 统计原始标签数
        raw_tags = set()
        for p in posts:
            if p.tags:
                for t in p.tags.split(","):
                    raw_tags.add(t.strip())
        print(f"标签合并前: {len(raw_tags)} 个独立标签")

        for i, post in enumerate(posts):
            # 合并标签
            post.tags = map_tags(post.tags)

            if (i + 1) % 30 == 0:
                print(f"  处理 {i + 1}/{len(posts)}...")
                await db.flush()

        await db.commit()

        # 统计新标签
        new_tags = {}
        for p in posts:
            if p.tags:
                for t in p.tags.split(","):
                    t = t.strip()
                    if t:
                        new_tags[t] = new_tags.get(t, 0) + 1

        print(f"\n标签合并后: {len(new_tags)} 个独立标签")
        print("\n标签分布:")
        for tag, count in sorted(new_tags.items(), key=lambda x: -x[1])[:50]:
            bar = "█" * min(count, 25)
            print(f"  {tag:>12} ({count:3}) {bar}")


if __name__ == "__main__":
    import asyncio
    asyncio.run(fix_posts())