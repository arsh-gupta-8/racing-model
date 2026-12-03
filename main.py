import arcade, math
from PIL import Image

WINDOW_WIDTH = 1280
WINDOW_HEIGHT = 720
WINDOW_TITLE = "Racing"

ACCELERATION = 300
DECELERATION = 500
MAX_SPEED = 500
FRICTION = 0.99

ANGLE_CHANGE = 120
DRIFT_ANGLE_MULTIPLIER = 1.6
NORMAL_GRIP = 10
DRIFT_GRIP = 2.2
DRIFT_DRAG = 0.985

CHECKPOINTS = [
  ((620, 850), (620, 1000))
]

class Game(arcade.Window):

  def __init__(self):
    super().__init__(WINDOW_WIDTH, WINDOW_HEIGHT, WINDOW_TITLE)

    self.background_color = arcade.csscolor.CORNFLOWER_BLUE
    self.spriteList = arcade.SpriteList()
    self.world_camera = arcade.Camera2D()

    self.track = arcade.Sprite(
      "sprites/track.png",
      scale=4,
    )

    self.track_mask = Image.open("sprites/track.png").convert("RGBA")
    
    self.car = arcade.Sprite(
      "sprites/Car.png",
      scale=0.25,
    )

    self.track.center_x = 670
    self.track.center_y = 920

    self.spriteList.append(self.track)

    self.car.center_x = WINDOW_WIDTH // 2
    self.car.center_y = WINDOW_HEIGHT // 2

    self.world_camera.position = (self.car.center_x, self.car.center_y)

    self.car.angle = 90
    self.car.speed = 0
    self.car.vel_x = 0
    self.car.vel_y = 0
    
    self.spriteList.append(self.car)

    self.left_pressed = False
    self.right_pressed = False
    self.up_pressed = False
    self.down_pressed = False
    self.space_pressed = False

    self.show_gates = True
    self.next_gate = 0
    self.checkpoint_sprites = self.draw_checkpoints(CHECKPOINTS)
    
    self.lap_count = 0


  def draw_checkpoints(self, checkpoints):
    gate_list = arcade.SpriteList()

    for gate_num, checkpoint in enumerate(checkpoints):
      c1 = checkpoint[0]
      c2 = checkpoint[1]
      height = math.hypot(c1[0] - c2[0], c1[1] - c2[1])
      width = 20

      gate = arcade.SpriteSolidColor(
        width = width,
        height = height,
        color = (0, 128, 0, 180)
      )

      gate.center_x = (c1[0] + c2[0]) / 2
      gate.center_y = (c1[1] + c2[1]) / 2

      gate.angle = math.degrees(math.atan2((c1[0] - c2[0]), (c1[1]) - c2[1]))
      gate_list.append(gate)

    return gate_list


  def on_draw(self):
    self.clear()
    self.world_camera.use()
    self.spriteList.draw()

    if self.show_gates:
      for i, gate in enumerate(self.checkpoint_sprites):
        gate.color = (0, 180, 0) if i == self.next_gate else (255, 122, 0)
      self.checkpoint_sprites.draw()


  def on_key_press(self, symbol, modifiers):
    if symbol in (arcade.key.W, arcade.key.UP):
      self.up_pressed = True
    elif symbol in (arcade.key.A, arcade.key.LEFT):
      self.left_pressed = True
    elif symbol in (arcade.key.S, arcade.key.DOWN):
      self.down_pressed = True
    elif symbol in (arcade.key.D, arcade.key.RIGHT):
      self.right_pressed = True
    elif symbol == arcade.key.SPACE:
      self.space_pressed = True


  def on_key_release(self, symbol, modifiers):
    if symbol in (arcade.key.W, arcade.key.UP):
      self.up_pressed = False
    elif symbol in (arcade.key.A, arcade.key.LEFT):
      self.left_pressed = False
    elif symbol in (arcade.key.S, arcade.key.DOWN):
      self.down_pressed = False
    elif symbol in (arcade.key.D, arcade.key.RIGHT):
      self.right_pressed = False
    elif symbol == arcade.key.SPACE:
      self.space_pressed = False


  def on_update(self, delta_time):
    track_scale_x, track_scale_y = self.track.scale
    half_w = (self.track_mask.width * track_scale_x) / 2
    half_h = (self.track_mask.height * track_scale_y) / 2

    px = int((self.car.center_x - (self.track.center_x - half_w)) / track_scale_x)
    py = int(self.track_mask.height - 1 - (self.car.center_y - (self.track.center_y - half_h)) / track_scale_y)
    
    on_track = False
    
    if 0 <= px < self.track_mask.width and 0 <= py < self.track_mask.height:
      _, _, _, alpha = self.track_mask.getpixel((px, py))
      on_track = alpha > 0

    # print(True) if on_track else print(False)
    
    angle_rad = math.radians(self.car.angle)

    if self.up_pressed and not self.down_pressed and self.car.speed <= MAX_SPEED:
      self.car.speed += ACCELERATION * delta_time
    elif not self.up_pressed and self.down_pressed and self.car.speed >= -MAX_SPEED / 2:
      self.car.speed -= DECELERATION * delta_time
    else:
      self.car.speed *= FRICTION

      if abs(self.car.speed) <= 2:
        self.car.speed = 0

    is_drifting = self.space_pressed and abs(self.car.speed) > 100
    turn_rate = ANGLE_CHANGE * (DRIFT_ANGLE_MULTIPLIER if is_drifting else 1.0)
    grip = DRIFT_GRIP if is_drifting else NORMAL_GRIP

    if is_drifting:
      self.car.speed *= DRIFT_DRAG

    if self.left_pressed and not self.right_pressed:
      if self.car.speed > 0:
        self.car.angle -= turn_rate * delta_time
      elif self.car.speed < 0:
        self.car.angle += turn_rate / 2 * delta_time
    elif not self.left_pressed and self.right_pressed:
      if self.car.speed > 0:
        self.car.angle += turn_rate * delta_time
      elif self.car.speed < 0:
        self.car.angle -= turn_rate / 2 * delta_time

    angle_rad = math.radians(self.car.angle)
    target_vx = self.car.speed * math.sin(angle_rad)
    target_vy = self.car.speed * math.cos(angle_rad)

    blend = min(1.0, grip * delta_time)
    self.car.vel_x += (target_vx - self.car.vel_x) * blend
    self.car.vel_y += (target_vy - self.car.vel_y) * blend

    self.car.center_x += self.car.vel_x * delta_time
    self.car.center_y += self.car.vel_y * delta_time

    self.world_camera.position = arcade.math.lerp_2d(
      self.world_camera.position,
      (self.car.center_x, self.car.center_y),
      0.15,
    )

    
def main():
  """Main function"""
  window = Game()
  arcade.run()


if __name__ == "__main__":
  main()