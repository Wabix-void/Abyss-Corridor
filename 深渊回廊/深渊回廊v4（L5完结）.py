# -*- coding: utf-8 -*-
"""
深渊回廊 (Abyss Corridor) v0.1
一条向下的地牢，三层敌人，一个 Boss。只用 Python 标准库，不用装任何第三方包。

运行方式：
    python main.py          手动玩
    python main.py --auto   自动演示（不用你操作，直接看战斗结果）
"""
import os
import random
import sys
import time
import json

# ============================================================
# 1. 角色基类：所有角色共有的属性和行为
# ============================================================
class Character:
    # 类属性：所有角色默认都有，子类可以覆盖成自己的职业名
    job_name = "角色"

    def __init__(self, name, hp, atk, defense):
        self.name = name          # 名字
        self.max_hp = hp          # 最大血量
        self.hp = hp              # 当前血量
        self.atk = atk            # 攻击力
        self.defense = defense    # 防御力
        self.skill_name = '无'
        self.skill_cd = 0
        self.cd_left = 0
        self.bag = []

    def is_alive(self):
        """血量大于 0 就还活着"""
        return self.hp > 0

    def take_damage(self, raw):
        """受到伤害。实际扣血 = 原始伤害 - 防御力，最少扣 1 点"""
        real = max(1, raw - self.defense)
        self.hp = max(0, self.hp - real)   # 血量不会变成负数
        return real

    def attack(self, target):
        """
        父类只规定"必须会攻击"这个动作，
        具体怎么打交给子类 —— 这就是【多态】。
        """
        raise NotImplementedError("子类必须自己实现 attack()")

    def tick_cooldown(self):
        """回合结束时调用"""
        self.cd_left = max(0,self.cd_left - 1)

    def can_use_skill(self):
        return self.cd_left == 0

    def use_skill(self,target):
        """放技能。成功返回True，冷却中返回False"""
        if not self.can_use_skill():
            return None
        self.cd_left = self.skill_cd
        return self.skill_effect(target)

    def skill_effect(self,target):
        raise NotImplementedError("子类实现具体技能")

    def turn_end(self):
        """
        每个角色"回合结束"时的额外效果。
        默认什么都不做，Boss 会重写这个方法来吸血。
        """
        pass

    def hp_bar(self, width=20):
        """用方块画出血量条"""
        filled = int(width * self.hp / self.max_hp) if self.max_hp else 0
        return "█" * filled + "░" * (width - filled)


# ============================================================
# 2. 玩家可选的三个职业：继承 Character，各自重写 attack()
# ============================================================
class Warrior(Character):
    """战士：血厚、稳定、能暴击"""
    job_name = "战士"

    def __init__(self, name="战士"):
        # super().__init__ 是调用父类的初始化方法，先把通用的属性设好
        super().__init__(name, hp=120, atk=18, defense=6)
        self.skill_name = '蓄力斩'
        self.skill_cd = 3
        self.cd_left = 0

    def attack(self, target):
        dmg = self.atk + random.randint(0, 6)
        if random.random() < 0.20:              # 20% 概率暴击
            dmg = int(dmg * 1.8)
            return f"★ {self.name} 重劈（暴击）", target.take_damage(dmg)
        return f"▸ {self.name} 挥剑", target.take_damage(dmg)

    def skill_effect(self, target):
        dmg = int(self.atk * 2 + 15)
        if random.random() < 0.10:
            dmg = int(dmg * 2)
            return f'★ {self.name}使用蓄力斩(暴击)，效果拔群,造成{target.take_damage(dmg)}点伤害',0
        return f'{self.name}使用蓄力斩,造成{target.take_damage(dmg)}点伤害',0
        


class Mage(Character):
    """法师：脆皮、高伤"""
    job_name = "法师"

    def __init__(self, name="法师"):
        super().__init__(name, hp=82, atk=25, defense=3)
        self.skill_name = '冰霜新星'
        self.skill_cd = 4         
        self.cd_left = 0          

    def attack(self, target):
        dmg = self.atk + random.randint(0, 10)
        return f"▸ {self.name} 火球术", target.take_damage(dmg)

    def skill_effect(self, target):                                                               
        dmg = int(self.atk * 1.3 + 10)
        if random.random() < 0.5:
            dmg += 10
            return f'★ {self.name}使用冰霜新星,造成{target.take_damage(dmg)}点伤害,并冻结敌人1回合',1                                                      
        return f'{self.name}使用冰霜新星,造成{target.take_damage(dmg)}点伤害',0                  
    

class Rogue(Character):
    """盗贼：连击，次数随机"""
    job_name = "盗贼"

    def __init__(self, name="盗贼"):
        super().__init__(name, hp=95, atk=12, defense=4)
        self.skill_name = '背刺'
        self.skill_cd = 3         
        self.cd_left = 0          

    def attack(self, target):
        hits = random.randint(1, 3)             # 打 1 到 3 下
        dmg = self.atk * hits + random.randint(0, 4)
        return f"▸ {self.name} 连击 x{hits}", target.take_damage(dmg)

    def skill_effect(self, target): 
        hits = random.randint(2,5)                                                                
        dmg = int(self.atk * hits * 1.5)                                                              
        return f'{self.name}使用背刺,造成{target.take_damage(dmg)}点伤害',0                       


class Assassin(Character):
    """刺客：高暴击，脆皮"""
    job_name = '刺客'

    def __init__(self,name = '刺客'):
        super().__init__(name,hp = 75,atk = 12,defense = 2)
        self.skill_name = '暗影突袭'
        self.skill_cd = 2       
        self.cd_left = 0        

    def attack(self, target):
        dmg = self.atk 
        if random.random() < 0.45:
            dmg = int(self.atk * 1.8)
            return f"★ {self.name} 命中弱点（暴击）", target.take_damage(dmg)
        return f"▸ {self.name} 偷袭", target.take_damage(dmg)

    def skill_effect(self, target):
        dmg = int(self.atk * 2 + 5)
        if random.random() < 0.45:
            dmg = int(dmg * 1.8)
            heal = int(dmg * random.random() * 0.5 + 12)
            self.hp = min(self.max_hp,heal + self.hp)       
            return f'★ {self.name}使用暗影突袭(暴击),造成{target.take_damage(dmg)}点伤害，吸收了{heal}点生命值',0
        heal = int(dmg * random.random() * 0.6 +8)
        self.hp = min(self.max_hp,heal + self.hp)                                     
        return f'{self.name}使用暗影突袭,造成{target.take_damage(dmg)}点伤害，吸收了{heal}点生命值',0


# ============================================================
# 3. 敌人：Enemy 是敌人的父类，具体怪物再继承它
# ============================================================
class Enemy(Character):
    def __init__(self, name, hp, atk, defense, reward=0):
        super().__init__(name, hp, atk, defense)
        self.reward = reward      # 击败后给的奖励（v0.1 还没用上，留给后面的关卡）

    def attack(self, target):
        dmg = self.atk + random.randint(0, 8)
        return f"▸ {self.name} 扑咬", target.take_damage(dmg)

    def loot(self,target):
        pass


class Slime(Enemy):
    """史莱姆：第一层的炮灰"""
    def __init__(self):
        super().__init__("史莱姆", hp=45, atk=10, defense=2, reward=10)

    def loot(self,target):
        if random.random() < 0.5:
            target.bag.append(HealingPotion())
            print(f'你拾取了{self.name}掉落的生命药水')


class Goblin(Enemy):
    """哥布林：第二层"""
    def __init__(self):
        super().__init__("哥布林", hp=70, atk=15, defense=4, reward=20)

    def loot(self,target):
        if random.random() < 0.5:
            target.bag.append(DamagePotion())
            print(f'你拾取了{self.name}掉落的伤害药水')


class AbyssGuard(Enemy):
    """Boss：每 3 回合恢复一次血量 —— 靠重写 turn_end() 实现"""
    def __init__(self):
        super().__init__("深渊守卫", hp=100, atk=13, defense=6, reward=100)
        self.turn_count = 0

    def turn_end(self):
        self.turn_count += 1
        if self.turn_count % 3 == 0 and self.is_alive():
            heal = min(10, self.max_hp - self.hp)
            if heal > 0:
                self.hp += heal
                print(f"  ◆ 深渊守卫吸收了深渊之力，恢复 {heal} 点血量")

    def attack(self, target):
        dmg = self.atk + random.randint(0, 10)
        return f"▸ {self.name} 挥动巨斧", target.take_damage(dmg)

# ============================================================
# 4. 道具系统
# ============================================================

class Item:
    def __init__(self, name):
        self.name = name

    def use(self, player, enemy):
        raise NotImplementedError("子类实现具体效果")

    def __str__(self):
        return self.name          # ← 决定 print 时显示什么

class HealingPotion(Item):
    def __init__(self):
        super().__init__("生命药水")

    def use(self, player, enemy):
        before = player.hp
        player.hp = min(player.max_hp, player.hp + 30)
        return f"回复了 {player.hp - before} 点血量"


class DamagePotion(Item):
    def __init__(self):
        super().__init__("伤害药水")

    def use(self, player, enemy):
        before = enemy.hp
        enemy.hp = max(0, enemy.hp - 45)
        return f"对 {enemy.name} 造成 {before - enemy.hp} 点伤害"
    

# ============================================================
# 5. 战斗系统
# ============================================================

def player_act_attack(player,enemy):
    msg, dmg = player.attack(enemy)   
    print(f"{msg}，造成 {dmg} 点伤害")
    return 'continue',0

def player_act_skill(player,enemy):
    result = player.use_skill(enemy)                  
    if result is None:                                
        print(f'技能冷却中，还需{player.cd_left}回合')
        return 'retry',0                                           
    txt, freeze = result                      
    print(txt)
    return 'continue',freeze

def player_act_use_prop(player,enemy):
    if len(player.bag) > 0:
        print(f'{player.name}打开背包，背包里面有{"、".join(f"[{i}]{x}"for i,x in enumerate(player.bag,1))}')
        while True:
            try:
                player_use_prop = int(input('请输入想选择的道具的序号 >')) - 1
                if player_use_prop < 0:
                    raise ValueError("序号超出范围")
                player_turn_use_prop = player.bag.pop(player_use_prop)
                break
            except:
                print('你输入的不是拥有的道具的序号，请重新输入')
        print(f'你使用了{player_turn_use_prop},{player_turn_use_prop.use(player,enemy)}')
        return 'continue',0
    else:
        print(f'{player.name}打开背包，发现里面空空如也...')
        return 'retry',0

def player_act_escape(player,enemy):
    print("你转身逃跑了。")
    return 'escape',0

player_act = {
    '1':player_act_attack,
    '2':player_act_skill,
    '3':player_act_use_prop,
    '4':player_act_escape,
    }


def battle(player, enemy, auto=False):
    """
    打一场。返回值是 (是否胜利, 是否逃跑)。
    auto=True 时玩家自动攻击，不需要键盘输入。
    """
    print(f"\n══════ 遭遇 {enemy.name} ══════")
    turn = 0

    while player.is_alive() and enemy.is_alive():
        turn += 1
        if turn > 100:
            print("战斗拖得太久，双方都退开了。")
            return False, False

        print(f"\n--- 第 {turn} 回合 ---")
        print(f"{player.name}  HP {player.hp_bar()} {player.hp}/{player.max_hp}")
        print(f"{enemy.name}  HP {enemy.hp_bar()} {enemy.hp}/{enemy.max_hp}")

        turn_skill = 0

        # 玩家出手
        if auto:
            action = "1"
            status, extra = player_act[action](player, enemy)
            turn_skill = extra
        else:
            while True:
                action = input("行动 [1]攻击 [2]技能 [3]道具 [4]逃跑 > ").strip()
                if action not in player_act:
                     print(f"只能输入{list(player_act.keys())}。")
                     continue
                player_turn_act = player_act[action]
                status,extra = player_turn_act(player,enemy)
                if status == "retry":
                    continue                                      # 重问
                if status == "escape":
                    return False, True                            # 真的退出战斗
                turn_skill = extra
                break

        if not enemy.is_alive():
            print(f"\n★ 击败了 {enemy.name}！")
            player.cd_left = 0
            enemy.loot(player)
            #midway_save(player,enemy)
            return True, False

        if turn_skill >= 1:
            turn_skill -= 1
            enemy.tick_cooldown()
            player.tick_cooldown()
            continue

        # 敌人出手
        msg, dmg = enemy.attack(player)
        print(f"{msg}，你受到 {dmg} 点伤害")
        enemy.turn_end()          # Boss 的回血写在这里

        if not player.is_alive():
            print("\n✖ 你倒下了……")
            return False, False

        #回合结束计数
        player.tick_cooldown()
        enemy.tick_cooldown()

    return player.is_alive(), False


# ============================================================
# 6. 主流程
# ============================================================
BANNER = """
╔══════════════════════════════════════════╗
║            深  渊  回  廊   v0.1          ║
║      向下走三层，尽头有东西在等你         ║
╚══════════════════════════════════════════╝
"""

def save_detection():
    if not os.path.exists('save.json'):
        return choise_character() 
    
    try:
        auto,player,floor_start,choice = load_game()
        print('检测到你已有存档')
        while True:
            open_the_save_file = input('请问你是否继续上个存档 [1]是 [2]否 >').strip()
            if open_the_save_file == '1':
                 print(f"\n{player.name} 作为【{player.job_name}】在经过一长段休整之后再次踏入了回廊……")
                 return auto,player,floor_start,choice
            elif open_the_save_file == '2':
                return choise_character()
            else:
                print('请输入 1 、 2 。')
    except Exception as e:
        print(f'[读档失败]{type(e).__name__}:{e}')
        return choise_character()

def midway_save(player,choice,floor):
    data = {
        'choice':choice,
        'name':player.name,
        'max_hp' : player.max_hp,
        'hp':player.hp,
        'atk' : player.atk,
        'defense' : player.defense,
        'bag':[item.name for item in player.bag],
        'floor_start':floor + 1
    }
    with open('save.json','w',encoding='UTF-8')as f:
        json.dump(data,f,ensure_ascii=False)


def load_game():
    with open('save.json','r',encoding='UTF-8')as f:
        data = json.load(f)

    auto = "--auto" in sys.argv
    choice = data['choice']

    jobs = {"1": Warrior, "2": Mage, "3": Rogue, "4":Assassin}
    job = jobs[data['choice']]
    player = job(data['name'])

    floor_start = data['floor_start']

    item_map = {"生命药水": HealingPotion, "伤害药水": DamagePotion}
    player.bag = [item_map[name]() for name in data["bag"]]

    player.name = data['name']
    player.max_hp = data['max_hp']
    player.hp = data['hp']
    player.atk = data['atk']
    player.defense = data['defense']

    return auto,player,floor_start,choice
    

def choise_character():
    auto = "--auto" in sys.argv
    global choice
    if auto:
        name, choice = "自动测试员", "1"
    else:
        name = input("给你的角色起个名字 > ").strip() or "无名者"
        print()
        print("选择职业：")
        print("  [1] 战士   HP 120 / 攻击 18 / 防御 6   血厚，能暴击")
        print("  [2] 法师   HP  82 / 攻击 25 / 防御 3   脆皮，高伤害")
        print("  [3] 盗贼   HP  95 / 攻击 12 / 防御 4   连击 1-3 次")
        print("  [4] 刺客   HP  75 / 攻击 12 / 防御 2   高暴击，脆皮")
        choice = input("职业 > ").strip()
        Character_list = ['1','2','3','4']
        while choice not in Character_list:
            print(f'只能输入 {Character_list} 。')
            choice = input("职业 > ").strip()

    # 字典的值可以是一个"类"本身，这样根据输入直接造出对应的对象
    jobs = {"1": Warrior, "2": Mage, "3": Rogue, "4":Assassin}
    job = jobs.get(choice)
    player = job(name)

    floor = 0
    
    print(f"\n{player.name} 作为【{player.job_name}】踏入了回廊……")

    midway_save(player,choice,floor)

    return auto,player,floor + 1,choice

    
def main():
    path = os.path.abspath(__file__)
    mtime = time.strftime("%m-%d %H:%M:%S", time.localtime(os.path.getmtime(path)))
    print(f">>> 运行中：{os.path.basename(path)}  最后保存 {mtime}")
    print(BANNER)

    floor_start = 1

    auto,player,floor_start,choice = save_detection() 

    monsters = [Slime(), Goblin(), AbyssGuard()]


    for floor, monster in enumerate(monsters[max(0,floor_start - 1):], start = floor_start):
        print(f"\n▼ 第 {floor} 层")
        win, escaped = battle(player, monster, auto)
        if not win:
            if escaped:
                print("你退回了安全的地方。")
            print("\n游戏结束。")
            if not auto:
                input("按回车退出……")
            return

        # 每打完一层，恢复一部分血量
        heal = min(player.max_hp // 3, player.max_hp - player.hp)
        if heal > 0:
            player.hp += heal
            print(f"▸ 你休息了一下，恢复 {heal} 点血量（{player.hp}/{player.max_hp}）")

        midway_save(player,choice,floor)

    print("""
╔══════════════════════════════════════════╗
║   你走出了回廊。                          ║
║   但更深处，还有回声在等着你……            ║
╚══════════════════════════════════════════╝
""")

    if os.path.exists('save.json'):
        os.remove('save.json')


if __name__ == "__main__":
    main()
