import json
import random
import datetime

def generate_history():
    data = {}
    now = datetime.datetime.now()
    year = now.year
    month = now.month
    
    # 生成本月前 28 天的数据
    for day in range(1, 29):
        # 30% 的概率这天没练习，跳过
        if random.random() < 0.3:
            continue
            
        date_str = f"{year}-{month:02d}-{day:02d}"
        
        # 随机生成做题数
        total = random.randint(10, 150)
        
        # 随机生成正确率 (40% - 100%)
        accuracy = random.uniform(0.4, 1.0)
        correct = int(total * accuracy)
        
        # 每日挑战逻辑
        challenge_done = False
        challenge_rank = None
        
        # 50% 概率完成了每日挑战
        if total >= 100 and random.random() < 0.5:
            challenge_done = True
            # 根据正确率决定评级
            rate_percent = int((correct / total) * 100)
            
            if rate_percent >= 100: challenge_rank = "S"
            elif rate_percent >= 85: challenge_rank = "A"
            elif rate_percent >= 70: challenge_rank = "B"
            elif rate_percent >= 60: challenge_rank = "C"
            else:
                # 正确率不够，视为挑战未通过
                challenge_done = False
                challenge_rank = None

        data[date_str] = {
            "total": total,
            "correct": correct,
            "challenge_done": challenge_done,
            "challenge_rank": challenge_rank
        }

    # 写入文件
    with open("history.json", "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)
    
    print(f"✅ 已生成测试数据到 history.json (包含 {len(data)} 条记录)")

if __name__ == "__main__":
    generate_history()