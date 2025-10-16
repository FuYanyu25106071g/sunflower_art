"""
Enhanced Interactive Sunflower Art - 美化版交互式向日葵艺术生成器
基于叶序学原理的生成艺术系统
"""

import pygame
import math
import sys
import os
from datetime import datetime

class SunflowerGenerator:
    def __init__(self, width=1200, height=800):
        self.width = width
        self.height = height
        self.init_pygame()
        self.reset_parameters()
        
    def init_pygame(self):
        """初始化Pygame"""
        pygame.init()
        self.screen = pygame.display.set_mode((self.width, self.height))
        pygame.display.set_caption("🌻 Interactive Sunflower Art - Mouse Wheel & Keys to Control")
        self.clock = pygame.time.Clock()
        
        # 加载字体
        try:
            self.font_large = pygame.font.Font(None, 32)
            self.font_medium = pygame.font.Font(None, 28)
            self.font_small = pygame.font.Font(None, 24)
        except:
            self.font_large = pygame.font.SysFont('arial', 32)
            self.font_medium = pygame.font.SysFont('arial', 28)
            self.font_small = pygame.font.SysFont('arial', 24)
        
        # 创建输出目录
        os.makedirs("outputs", exist_ok=True)
    
    def reset_parameters(self):
        """重置所有参数到初始状态"""
        self.max_seeds = 2000
        self.current_seeds = 0
        self.angle_0 = 137.5  # 黄金角度
        self.c = 12.0         # 缩放系数
        self.growth_speed = 1.5
        self.is_growing = True
        self.seeds = []
        self.flower_size = 1.0
        self.seed_shape = "hexagon"  # 种子形状：hexagon, diamond, star, circle
        
        # 优雅的颜色配置
        self.background_color = (10, 15, 25)  # 深空蓝
        self.seed_colors = self.generate_elegant_palette()
        
        # UI状态
        self.show_help = True
    
    def generate_elegant_palette(self):
        """生成优雅的颜色调色板"""
        return [
            (255, 255, 180),   # 奶油黄 - 中心
            (255, 230, 120),   # 浅金黄
            (255, 200, 80),    # 金黄色
            (255, 170, 50),    # 橙黄色
            (255, 140, 30),    # 橙色
            (220, 110, 20),    # 深橙色
            (180, 80, 10),     # 红棕色
            (120, 50, 5)       # 暗棕色
        ]
    
    def calculate_seed_position(self, index):
        """计算单个种子的位置和属性"""
        angle = index * math.radians(self.angle_0)
        radius = self.c * math.sqrt(index) * self.flower_size
        
        x = radius * math.cos(angle)
        y = radius * math.sin(angle)
        
        # 大小计算
        base_size = 3 * self.flower_size
        size = max(1.5, base_size + 6 - radius / 50)
        
        # 颜色渐变
        progress = index / self.max_seeds
        color_index = min(int(progress * len(self.seed_colors)), len(self.seed_colors) - 1)
        
        if color_index < len(self.seed_colors) - 1:
            color1 = self.seed_colors[color_index]
            color2 = self.seed_colors[color_index + 1]
            blend_factor = (progress * len(self.seed_colors)) - color_index
            color = self.interpolate_color(color1, color2, blend_factor)
        else:
            color = self.seed_colors[color_index]
        
        return {
            'x': x, 'y': y, 'size': size, 'color': color,
            'angle': angle, 'radius': radius, 'progress': progress
        }
    
    def interpolate_color(self, color1, color2, factor):
        """在两个颜色之间插值"""
        r = int(color1[0] + (color2[0] - color1[0]) * factor)
        g = int(color1[1] + (color2[1] - color1[1]) * factor)
        b = int(color1[2] + (color2[2] - color1[2]) * factor)
        return (r, g, b)
    
    def draw_seed(self, x, y, size, color, shape):
        """绘制不同形状的种子"""
        if shape == "hexagon":
            self.draw_hexagon(x, y, size, color)
        elif shape == "diamond":
            self.draw_diamond(x, y, size, color)
        elif shape == "star":
            self.draw_star(x, y, size * 0.8, color)
        else:  # circle as fallback
            pygame.draw.circle(self.screen, color, (int(x), int(y)), int(size))
    
    def draw_hexagon(self, x, y, size, color):
        """绘制六边形"""
        points = []
        for i in range(6):
            angle = math.radians(60 * i - 30)
            px = x + size * math.cos(angle)
            py = y + size * math.sin(angle)
            points.append((px, py))
        pygame.draw.polygon(self.screen, color, points)
    
    def draw_diamond(self, x, y, size, color):
        """绘制菱形"""
        points = [
            (x, y - size),      # 上
            (x + size, y),      # 右
            (x, y + size),      # 下
            (x - size, y)       # 左
        ]
        pygame.draw.polygon(self.screen, color, points)
    
    def draw_star(self, x, y, size, color):
        """绘制星星"""
        points = []
        for i in range(10):
            angle = math.radians(36 * i - 90)
            radius = size if i % 2 == 0 else size * 0.4
            px = x + radius * math.cos(angle)
            py = y + radius * math.sin(angle)
            points.append((px, py))
        pygame.draw.polygon(self.screen, color, points)
    
    def update_seeds(self):
        """更新种子生长状态"""
        if self.is_growing and self.current_seeds < self.max_seeds:
            growth_rate = self.growth_speed * (self.c / 12)
            self.current_seeds += growth_rate
            self.current_seeds = min(self.current_seeds, self.max_seeds)
            
            # 重新计算所有种子位置
            self.seeds = []
            for i in range(int(self.current_seeds)):
                self.seeds.append(self.calculate_seed_position(i))
    
    def draw(self):
        """绘制所有元素"""
        # 绘制星空背景
        self.draw_starry_background()
        
        center_x, center_y = self.width // 2, self.height // 2
        
        # 绘制所有种子
        for seed in self.seeds:
            screen_x = center_x + seed['x']
            screen_y = center_y + seed['y']
            
            # 使用选择的形状绘制种子
            self.draw_seed(screen_x, screen_y, seed['size'], seed['color'], self.seed_shape)
        
        # 绘制UI信息
        self.draw_ui()
    
    def draw_starry_background(self):
        """绘制星空背景"""
        self.screen.fill(self.background_color)
        
        # 添加一些星星
        for i in range(50):
            x = (i * 137) % self.width
            y = (i * 89) % self.height
            brightness = 50 + (i * 3) % 150
            size = 1 + (i % 3)
            pygame.draw.circle(self.screen, (brightness, brightness, brightness), (x, y), size)
    
    def draw_ui(self):
        """绘制用户界面和信息"""
        if not self.show_help:
            return
            
        # 半透明UI背景
        ui_bg = pygame.Surface((380, 320), pygame.SRCALPHA)
        ui_bg.fill((0, 0, 0, 180))
        self.screen.blit(ui_bg, (20, 20))
        
        # 参数显示
        info_lines = [
            f"Seeds: {len(self.seeds)}/{self.max_seeds}",
            f"Angle: {self.angle_0:.2f}°",
            f"Scale: {self.c:.2f}",
            f"Size: {self.flower_size:.2f}",
            f"Shape: {self.seed_shape}",
            f"Status: {'GROWING' if self.is_growing else 'PAUSED'}",
        ]
        
        for i, line in enumerate(info_lines):
            color = (255, 255, 200)
            font = self.font_medium
            text_surface = font.render(line, True, color)
            self.screen.blit(text_surface, (40, 40 + i * 26))
        
        # 控制说明
        controls_y = 190
        control_lines = [
            "CONTROLS:",
            "Mouse Wheel: Flower Size",
            "↑↓ Arrows: Angle",
            "←→ Arrows: Scale", 
            "1-4: Shapes (1=Hex, 2=Diamond, 3=Star, 4=Circle)",
            "Space: Pause/Resume",
            "R: Reset",
            "H: Toggle Help",
            "S: Save Screenshot",
            "ESC: Exit"
        ]
        
        for i, line in enumerate(control_lines):
            color = (200, 230, 255) if i == 0 else (180, 220, 255)
            font = self.font_medium if i == 0 else self.font_small
            text_surface = font.render(line, True, color)
            self.screen.blit(text_surface, (40, controls_y + i * 22))
    
    def handle_events(self):
        """处理用户输入事件"""
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return False
            
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    return False
                elif event.key == pygame.K_SPACE:
                    self.is_growing = not self.is_growing
                elif event.key == pygame.K_r:
                    self.reset_parameters()
                elif event.key == pygame.K_s:
                    self.save_screenshot()
                elif event.key == pygame.K_h:
                    self.show_help = not self.show_help
                elif event.key == pygame.K_1:
                    self.seed_shape = "hexagon"
                elif event.key == pygame.K_2:
                    self.seed_shape = "diamond"
                elif event.key == pygame.K_3:
                    self.seed_shape = "star"
                elif event.key == pygame.K_4:
                    self.seed_shape = "circle"
            
            elif event.type == pygame.MOUSEWHEEL:
                # 修复滚轮控制 - 使用正确的event.y
                self.flower_size += event.y * 0.15
                self.flower_size = max(0.2, min(5.0, self.flower_size))
                print(f"Flower size: {self.flower_size:.2f}")  # 调试信息
        
        # 处理连续按键
        keys = pygame.key.get_pressed()
        if keys[pygame.K_LEFT]:
            self.c = max(5.0, self.c - 0.15)
        if keys[pygame.K_RIGHT]:
            self.c = min(25.0, self.c + 0.15)
        if keys[pygame.K_UP]:
            self.angle_0 += 0.2
        if keys[pygame.K_DOWN]:
            self.angle_0 -= 0.2
        
        return True
    
    def save_screenshot(self):
        """保存当前画面为图片"""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"outputs/sunflower_{self.seed_shape}_size{self.flower_size:.1f}_{timestamp}.png"
        pygame.image.save(self.screen, filename)
        print(f"💾 Screenshot saved: {filename}")
    
    def run(self):
        """主运行循环"""
        running = True
        print("🎨 Enhanced Interactive Sunflower Art Generator Started!")
        print("💡 Use Mouse Wheel to adjust flower size")
        print("💡 Press 1-4 to change seed shapes")
        
        while running:
            running = self.handle_events()
            self.update_seeds()
            self.draw()
            
            pygame.display.flip()
            self.clock.tick(60)
        
        pygame.quit()
        sys.exit()

def main():
    """程序入口点"""
    print("=" * 60)
    print("       ENHANCED INTERACTIVE SUNFLOWER ART GENERATOR")
    print("       Based on Phyllotaxis Mathematical Principles")
    print("=" * 60)
    
    try:
        generator = SunflowerGenerator()
        generator.run()
    except Exception as e:
        print(f"❌ Error running program: {e}")
        import traceback
        traceback.print_exc()
        input("Press Enter to exit...")

if __name__ == "__main__":
    main()