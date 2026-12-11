import pygame, sys, random, math
import asyncio

pygame.init()
W, H = 900, 750  
sc = pygame.display.set_mode((W, H))
clock = pygame.time.Clock()
font = pygame.font.SysFont("Arial", 26, bold=True)
small_font = pygame.font.SysFont("Arial", 18)

WHITE, GREEN, RED, BLUE, GOLD = (255,255,255), (46, 204, 113), (231, 76, 60), (52, 152, 219), (241, 196, 15)
DARK, FIELD, ROAD = (44, 62, 80), (39, 174, 96), (127, 140, 141)

class Entity:
    def __init__(self, x, y, hp, dmg, r, side, name=""):
        self.x, self.y, self.hp, self.max_hp = x, y, hp, hp
        self.dmg, self.r, self.side, self.name = dmg, r, side, name
        self.cooldown = 0
    def draw(self):
        color = RED if self.side == 'ai' else BLUE
        if self.name == 'main':  
            pygame.draw.rect(sc, color, (self.x-25, self.y-25, 50, 50), border_radius=10)
            pygame.draw.polygon(sc, GOLD, [(self.x-15, self.y-25), (self.x, self.y-40), (self.x+15, self.y-25)])
        else:  
            pygame.draw.circle(sc, color, (int(self.x), int(self.y)), self.r)
        
        if self.hp > 0:
            w = 40 if self.name == 'main' else 30
            pygame.draw.rect(sc, (0,0,0), (self.x - w//2, self.y - self.r - 12, w, 6))
            pygame.draw.rect(sc, GREEN, (self.x - w//2, self.y - self.r - 12, w * (self.hp/self.max_hp), 6))

async def menu():
    while True:
        sc.fill(DARK)
        txt = font.render("CLASH ROYALE PYTHON - SCORE AND TIME", True, GOLD)
        btn = font.render("PRESS ENTER TO START", True, WHITE)
        sc.blit(txt, (W//2 - txt.get_width()//2, H//3))
        sc.blit(btn, (W//2 - btn.get_width()//2, H//2))
        pygame.display.flip()
        for e in pygame.event.get():
            if e.type == pygame.QUIT: pygame.quit(); sys.exit()
            if e.type == pygame.KEYDOWN and e.key == pygame.K_RETURN: return
        await asyncio.sleep(0)

async def game():
    bases = [
        Entity(450, 60, 3000, 60, 30, 'ai', 'main'), Entity(200, 120, 1500, 35, 22, 'ai'), Entity(700, 120, 1500, 35, 22, 'ai'),
        Entity(450, 620, 3000, 60, 30, 'p', 'main'), Entity(200, 560, 1500, 35, 22, 'p'), Entity(700, 560, 1500, 35, 22, 'p')
    ]
    units, elix = [], 5.0
    
    TOTAL_SECONDS = 60
    DOUBLE_ELIXIR_SECONDS = 30  
    
    game_time = TOTAL_SECONDS * 60 
    cards = [{'name': 'Lich', 'cost': 4, 'r': 250}, {'name': 'Tank', 'cost': 5, 'r': 400}, {'name': 'Goblins', 'cost': 3, 'r': 550}]
    dragged_card = None
    p_score, ai_score = 0, 0

    while game_time > 0:
        sc.fill(FIELD)
        pygame.draw.rect(sc, ROAD, (0, H//2 - 20, W, 40))  
        game_time -= 1
        
        sec_left = max(0, game_time // 60)
        is_double = sec_left <= DOUBLE_ELIXIR_SECONDS
        elix = min(10, elix + (0.04 if is_double else 0.02))

        pygame.draw.rect(sc, DARK, (0, H - 100, W, 100))
        sc.blit(font.render(f"Elixir: {int(elix)}", True, GOLD), (25, H - 60))
        
        if is_double:
            sc.blit(small_font.render("X2 ELIXIR!", True, RED), (25, H - 90))

        sc.blit(font.render(f"TIME: {sec_left}s", True, WHITE if sec_left > 15 else RED), (W - 170, 20))
        sc.blit(font.render(f"SCORE: Player {p_score} : {ai_score} AI", True, WHITE), (20, 20))

        mx, my = pygame.mouse.get_pos()
        for c in cards:
            is_dragged = (dragged_card == c)
            cx, cy = (mx, my) if is_dragged else (c['r'] + 50, H - 50)
            pygame.draw.rect(sc, GOLD if elix >= c['cost'] else ROAD, (cx-45, cy-35, 90, 70), border_radius=5)
            txt = small_font.render(f"{c['name']} ({c['cost']})", True, DARK if is_dragged else WHITE)
            sc.blit(txt, (cx - txt.get_width()//2, cy - 10))

        for b in bases[:]:
            if b.hp <= 0:
                if b.name == 'main': 
                    if b.side == 'ai': return f"VICTORY {p_score + 3}:{ai_score}"
                    else: return f"DEFEAT {p_score}:{ai_score + 3}"
                else:
                    if b.side == 'ai': p_score += 1
                    else: ai_score += 1
                bases.remove(b); continue
            
            b.draw()
            targets = [u for u in units if u.side != b.side]
            if targets and b.cooldown <= 0:
                nearest = min(targets, key=lambda u: (u.x-b.x)**2 + (u.y-b.y)**2)
                if (nearest.x-b.x)**2 + (nearest.y-b.y)**2 < 220**2:
                    nearest.hp -= b.dmg; b.cooldown = 40
            b.cooldown -= 1

        for u in units[:]:
            if u.hp <= 0: units.remove(u); continue
            u.draw()
            enemies = [b for b in bases if b.side != u.side] + [e for e in units if e.side != u.side]
            if enemies:
                target = min(enemies, key=lambda e: (e.x-u.x)**2 + (e.y-u.y)**2)
                dx, dy = target.x - u.x, target.y - u.y
                dist = math.hypot(dx, dy)
                if dist < u.r + target.r + 5:
                    if u.cooldown <= 0: target.hp -= u.dmg; u.cooldown = 35
                else:
                    u.x += (dx/dist) * 1.8
                    u.y += (dy/dist) * 1.8
            u.cooldown -= 1

        if random.random() < 0.012:
            units.append(Entity(random.randint(150, 750), 160, 450, 20, 12, 'ai'))

        for e in pygame.event.get():
            if e.type == pygame.QUIT: pygame.quit(); sys.exit()
            if e.type == pygame.MOUSEBUTTONDOWN:
                for c in cards:
                    if (c['r'] + 50 - 45 < mx < c['r'] + 50 + 45) and (H - 50 - 35 < my < H - 50 + 35):
                        if elix >= c['cost']: dragged_card = c
            if e.type == pygame.MOUSEBUTTONUP:
                if dragged_card:
                    if H // 2 < my < H - 100: 
                        elix -= dragged_card['cost']
                        if dragged_card['name'] == 'Lich': units.append(Entity(mx, my, 600, 45, 12, 'p'))
                        elif dragged_card['name'] == 'Tank': units.append(Entity(mx, my, 1600, 20, 18, 'p'))
                        elif dragged_card['name'] == 'Goblins':
                            for j in range(3): units.append(Entity(mx + (j-1)*25, my + random.randint(-10,10), 250, 25, 8, 'p'))
                    dragged_card = None

        pygame.display.flip()
        clock.tick(60)
        await asyncio.sleep(0)
        
    if p_score > ai_score: return f"VICTORY {p_score}:{ai_score}"
    elif ai_score > p_score: return f"DEFEAT {p_score}:{ai_score}"
    return f"DRAW {p_score}:{ai_score}"

async def main():
    while True:
        await menu()  
        res = await game()  
        
        is_win = "VICTORY" in res
        coins = [{"x": W//2, "y": H//2, "vx": random.uniform(-4, 4), "vy": random.uniform(-8, -2)} for _ in range(50)] if is_win else []
        
        waiting = True
        while waiting:
            sc.fill(DARK)
            txt = font.render(f"RESULT: {res}", True, GOLD if is_win else WHITE)
            sc.blit(txt, (W//2 - txt.get_width()//2, H//3))
            
            for c in coins:
                c["x"] += c["vx"]
                c["y"] += c["vy"]
                c["vy"] += 0.2
                pygame.draw.circle(sc, GOLD, (int(c["x"]), int(c["y"])), 8)
                pygame.draw.circle(sc, (212, 175, 55), (int(c["x"]), int(c["y"])), 8, 2)
                
            restart_txt = small_font.render("Press ENTER to return to menu", True, WHITE)
            sc.blit(restart_txt, (W//2 - restart_txt.get_width()//2, H - 100))
            
            pygame.display.flip()
            clock.tick(60)
            await asyncio.sleep(0)  
            
            for e in pygame.event.get():
                if e.type == pygame.QUIT: pygame.quit(); sys.exit()
                if e.type == pygame.KEYDOWN and e.key == pygame.K_RETURN: waiting = False

asyncio.run(main())
