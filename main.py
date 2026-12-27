import arcade
from math import atan, degrees

SCREEN_WIDTH = 1280
SCREEN_HEIGHT = 720
SPEED = 10


class Player(arcade.Sprite):
    def __init__(self):
        super().__init__()
        self.texture = arcade.load_texture(':resources:images/enemies/slimePurple.png')
        self.scale = 0.5


class Gun(arcade.Sprite):
    def __init__(self):
        super().__init__()
        self.texture_gun = arcade.load_texture('assets/gun.png')
        self.texture_gun_mirror = arcade.load_texture('assets/gun_mirror.png')
        self.is_texture_mirrored = False
        self.scale = 0.1

    def apply_texture(self, ux: float):
        '''
        Ставит текстуру в зависимости от положения оружия
        :param ux: Направления оружия по x
        :return:
        '''
        if ux > 0 and not self.is_texture_mirrored:
            self.texture = self.texture_gun_mirror
            self.is_texture_mirrored = True
        elif ux < 0 and self.is_texture_mirrored:
            self.texture = self.texture_gun
            self.is_texture_mirrored = False

class MyWindow(arcade.Window):
    def __init__(self, width, height, title):
        super().__init__(width, height, title)
        arcade.set_background_color(arcade.color.GRAY)

    def setup(self):
        self.world_camera = arcade.Camera2D()

        self.player = Player()
        self.player.center_x = SCREEN_WIDTH // 2
        self.player.center_y = SCREEN_HEIGHT // 2
        self.right = False
        self.left = False

        self.gun = Gun()
        self.gun.center_x = SCREEN_WIDTH // 2
        self.gun.center_y = SCREEN_HEIGHT // 2
        self.ux = 0.0
        self.uy = 0.0
        self.mouse_x = 0
        self.mouse_y = 0

        self.boost_x = 0 # ускорение по x

        self.player_sprites = arcade.SpriteList()
        self.player_sprites.extend([self.player, self.gun])

        self.tile_map = arcade.load_tilemap(":resources:/tiled_maps/level_1.json", scaling=0.5)  # Во встроенных ресурсах есть даже уровни!
        self.scene = arcade.Scene.from_tilemap(self.tile_map)

        self.physics = arcade.PhysicsEnginePlatformer(self.player, self.scene["Platforms"])

    def on_draw(self):
        self.clear()
        self.world_camera.use()
        self.player_sprites.draw()
        self.scene.draw()

    def on_update(self, delta_time: float) -> bool | None:
        # self.player.update(delta_time)
        self.update_gun()
        # Логика boost
        if self.boost_x:
            '''if self.boost_x > SPEED / 3 and self.left:
                self.boost_x = SPEED / 3
                # self.player.change_x = -SPEED
            if self.boost_x < -SPEED / 3 and self.right:
                self.boost_x = -SPEED / 3
                # self.player.change_x = SPEED'''

            if self.boost_x > 0:
                self.player.change_x -= SPEED * delta_time
                self.boost_x -= SPEED * delta_time
            else:
                self.player.change_x += SPEED * delta_time
                self.boost_x += SPEED * delta_time

            if int(self.boost_x * 10) == 0:
                self.boost_x = 0
                if self.right and not self.left:
                    self.player.change_x = SPEED
                elif self.left and not self.right:
                    self.player.change_x = -SPEED
                else:
                    self.player.change_x = 0


            if self.is_touching_wall():
                self.player.change_x -= self.boost_x
                self.boost_x = 0

        self.physics.update()

        target = (self.player.center_x, self.player.center_y)
        cx, cy = self.world_camera.position
        smooth = (cx + (target[0] - cx) * 0.1,
                  cy + (target[1] - cy) * 0.1)

        self.world_camera.position = (smooth[0], smooth[1])

    def is_touching_wall(self, distance: int = 2) -> bool:
        '''
        Проверяет упор в стену, в сторону которой движется
        :param distance:
        :return:
        '''
        if self.player.change_x > 0:
            self.player.center_x += distance
            hit_list = arcade.check_for_collision_with_list(self.player, self.scene["Platforms"])
            self.player.center_x -= distance
        else:
            self.player.center_x -= distance
            hit_list = arcade.check_for_collision_with_list(self.player, self.scene["Platforms"])
            self.player.center_x += distance

        return len(hit_list) > 0

    def on_key_press(self, key, modifiers):
        if key == arcade.key.D:
            self.player.change_x += SPEED
            self.right = True
        if key == arcade.key.A:
            self.player.change_x -= SPEED
            self.left = True
        if key == arcade.key.SPACE:
            self.boost_x -= self.ux * SPEED
            self.player.change_x -= self.ux * SPEED
            self.player.change_y -= self.uy * SPEED * 2

    def on_key_release(self, key, modifiers):
        if key == arcade.key.D:
            self.player.change_x -= SPEED
            self.right = False
        if key == arcade.key.A:
            self.player.change_x += SPEED
            self.left = False

    def on_mouse_motion(self, mx: int, my: int, dx: int, dy: int):
        self.mouse_x = mx
        self.mouse_y = my

    def update_gun(self):
        x1, y1 = self.player.center_x, self.player.center_y
        world_pos = self.world_camera.unproject((self.mouse_x, self.mouse_y))
        x2, y2 = world_pos.x, world_pos.y

        vx = x2 - x1
        vy = y2 - y1
        L = (vx ** 2 + vy ** 2) ** 0.5
        self.ux = vx / L # направление пистолета по x от -1 до 1
        self.uy = vy / L # направление пистолета по y от -1 до 1

        x = x1 + 50 * self.ux
        y = y1 + 50 * self.uy

        self.gun.position = (x, y)
        if self.uy != 0:
            if self.uy > 0:
                self.gun.angle = degrees(atan(self.ux / self.uy)) + 90
            else:
                self.gun.angle = degrees(atan(self.ux / self.uy)) - 90
        self.gun.apply_texture(self.ux)


def setup_game(width=800, height=600, title="Test"):
    game = MyWindow(width, height, title)
    game.setup()
    return game


def main():
    setup_game(SCREEN_WIDTH, SCREEN_HEIGHT)
    arcade.run()


if __name__ == "__main__":
    main()