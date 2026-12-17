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

    def attack(self, target):
        dmg = self.atk + random.randint(0, 6)
        if random.random() < 0.20:              # 20% 概率暴击
            dmg = int(dmg * 1.8)
            return f"★ {self.name} 重劈（暴击）", target.take_damage(dmg)
        return f"▸ {self.name} 挥剑", target.take_damage(dmg)


class Mage(Character):
    """法师：脆皮、高伤"""
    job_name = "法师"

    def __init__(self, name="法师"):
        super().__init__(name, hp=82, atk=25, defense=3)

    def attack(self, target):
        dmg = self.atk + random.randint(0, 10)
        return f"▸ {self.name} 火球术", target.take_damage(dmg)


class Rogue(Character):
    """盗贼：连击，次数随机"""
    job_name = "盗贼"

    def __init__(self, name="盗贼"):
        super().__init__(name, hp=95, atk=12, defense=4)

    def attack(self, target):
        hits = random.randint(1, 3)             # 打 1 到 3 下
        dmg = self.atk * hits + random.randint(0, 4)
        return f"▸ {self.name} 连击 x{hits}", target.take_damage(dmg)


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


class Slime(Enemy):
    """史莱姆：第一层的炮灰"""
    def __init__(self):
        super().__init__("史莱姆", hp=45, atk=10, defense=2, reward=10)


class Goblin(Enemy):
    """哥布林：第二层"""
    def __init__(self):
        super().__init__("哥布林", hp=70, atk=15, defense=4, reward=20)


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
# 4. 战斗系统
# ============================================================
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

        if auto:
            action = "1"
        else:
            while True:
                action = input("行动 [1]攻击  [2]逃跑 > ").strip()
                if action == "1":
                    break
                elif action == "2":
                    print("你转身逃跑了。")
                    return False, True
                else:
                    print("只能输入 1 或 2。")
                 
        # 玩家出手
        msg, dmg = player.attack(enemy)
        print(f"{msg}，造成 {dmg} 点伤害")
        if not enemy.is_alive():
            print(f"\n★ 击败了 {enemy.name}！")
            return True, False

        # 敌人出手
        msg, dmg = enemy.attack(player)
        print(f"{msg}，你受到 {dmg} 点伤害")
        enemy.turn_end()          # Boss 的回血写在这里

        if not player.is_alive():
            print("\n✖ 你倒下了……")
            return False, False

    return player.is_alive(), False


# ============================================================
# 5. 主流程
# ============================================================
BANNER = """
╔══════════════════════════════════════════╗
║            深  渊  回  廊   v0.1          ║
║      向下走三层，尽头有东西在等你         ║
╚══════════════════════════════════════════╝
"""


def main():
    auto = "--auto" in sys.argv
    path = os.path.abspath(__file__)
    mtime = time.strftime("%m-%d %H:%M:%S", time.localtime(os.path.getmtime(path)))
    print(f">>> 运行中：{os.path.basename(path)}  最后保存 {mtime}")
    print(BANNER)

    if auto:
        name, choice = "自动测试员", "1"
    else:
        name = input("给你的角色起个名字 > ").strip() or "无名者"
        print()
        print("选择职业：")
        print("  [1] 战士   HP 120 / 攻击 18 / 防御 6   血厚，能暴击")
        print("  [2] 法师   HP  82 / 攻击 25 / 防御 3   脆皮，高伤害")
        print("  [3] 盗贼   HP  95 / 攻击 12 / 防御 4   连击 1-3 次")
        choice = input("职业 > ").strip()

    # 字典的值可以是一个"类"本身，这样根据输入直接造出对应的对象
    jobs = {"1": Warrior, "2": Mage, "3": Rogue}
    job = jobs.get(choice, Warrior)
    player = job(name)
    print(f"\n{player.name} 作为【{player.job_name}】踏入了回廊……")

    monsters = [Slime(), Goblin(), AbyssGuard()]

    for floor, monster in enumerate(monsters, start=1):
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

    print("""
╔══════════════════════════════════════════╗
║   你走出了回廊。                          ║
║   但更深处，还有回声在等着你……            ║
╚══════════════════════════════════════════╝
""")


if __name__ == "__main__":
    main()
