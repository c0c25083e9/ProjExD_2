import os
import random
import sys
import time
import pygame as pg


WIDTH, HEIGHT = 1100, 650
DELTA = {
    pg.K_UP: (0, -5),#こうかとんを上に5
    pg.K_DOWN: (0, +5),#こうかとんを下に5
    pg.K_LEFT: (-5, 0),#こうかとんを左に5
    pg.K_RIGHT: (+5, 0),#こうかとんを右に5
}
os.chdir(os.path.dirname(os.path.abspath(__file__)))


def check_bound(obj_rct: pg.Rect) -> tuple[bool, bool]:
    """
    引数：こうかとんRectか爆弾Rect
    戻り値：タプル（横方向判定結果，縦方向判定結果）
    画面内ならTrue，画面外ならFalse
    """
    yoko, tate = True, True
    if obj_rct.left < 0 or WIDTH < obj_rct.right: #よこ判定 
        yoko = False
    if obj_rct.top < 0 or HEIGHT < obj_rct.bottom: #縦判定
        tate = False
    return yoko, tate


def gameover(screen: pg.Surface) -> None:
    """
    ゲームオーバー画面を5秒間表示する
    引数：画面Surface
    戻り値：なし
    """
    black_img = pg.Surface((WIDTH, HEIGHT))  # 黒い画面用のSurface
    black_img.set_alpha(200)  # 半透明にする
    fonto = pg.font.Font(None, 80)
    txt = fonto.render("Game Over", True, (255, 255, 255))
    black_img.blit(txt, [WIDTH//2 - txt.get_width()//2, HEIGHT//2 - txt.get_height()//2])
    cry_img = pg.image.load("fig/8.png")  # 泣いているこうかとん
    black_img.blit(cry_img, [WIDTH//2 - 250, HEIGHT//2 - cry_img.get_height()//2])
    black_img.blit(cry_img, [WIDTH//2 + 190, HEIGHT//2 - cry_img.get_height()//2])
    screen.blit(black_img, [0, 0])
    pg.display.update()
    time.sleep(5)


def init_bb_imgs() -> tuple[list[pg.Surface], list[int]]:
        """
        大きさの違う爆弾Surfaceのリストと、加速度のリストを作る
        引数：なし
        戻り値：タプル（爆弾Surfaceのリスト，加速度のリスト）
        """
        bb_imgs = []
        for r in range(1, 11):
            bb_img = pg.Surface((20*r, 20*r))
            pg.draw.circle(bb_img, (255, 0, 0), (10*r, 10*r), 10*r)
            bb_img.set_colorkey((0, 0, 0))  # 黒い部分を透明にする
            bb_imgs.append(bb_img)
        bb_accs = [a for a in range(1, 11)]
        return bb_imgs, bb_accs


def get_kk_imgs() -> dict[tuple[int, int], pg.Surface]:
    """
    移動量タプルに対応するこうかとん画像Surfaceの辞書を作る
    引数：なし
    戻り値：辞書（キー：移動量の合計タプル，値：rotozoomしたSurface）
    """
    kk_img = pg.image.load("fig/3.png")  # 左向きの元画像
    kk_img_r = pg.transform.flip(kk_img, True, False)  # 右向きの画像
    kk_dict = {
        (0, 0): pg.transform.rotozoom(kk_img, 0, 0.9),  # キー押下なし
        (+5, 0): pg.transform.rotozoom(kk_img_r, 0, 0.9),  # 右
        (+5, -5): pg.transform.rotozoom(kk_img_r, 45, 0.9),  # 右上
        (0, -5): pg.transform.rotozoom(kk_img_r, 90, 0.9),  # 上
        (-5, -5): pg.transform.rotozoom(kk_img, -45, 0.9),  # 左上
        (-5, 0): pg.transform.rotozoom(kk_img, 0, 0.9),  # 左
        (-5, +5): pg.transform.rotozoom(kk_img, 45, 0.9),  # 左下
        (0, +5): pg.transform.rotozoom(kk_img_r, -90, 0.9),  # 下
        (+5, +5): pg.transform.rotozoom(kk_img_r, -45, 0.9),  # 右下
    }
    return kk_dict


def calc_orientation(org: pg.Rect, dst: pg.Rect,
                     current_xy: tuple[float, float]) -> tuple[float, float]:
    """
    爆弾からこうかとんへ向かう方向ベクトルを計算する
    引数1 org：爆弾Rect
    引数2 dst：こうかとんRect
    引数3 current_xy：現在の速度ベクトル
    戻り値：タプル（横方向速度，縦方向速度）
    距離が300未満なら、慣性として現在の速度ベクトルをそのまま返す
    """
    diff_x = dst.centerx - org.centerx
    diff_y = dst.centery - org.centery
    norm = (diff_x**2 + diff_y**2) ** 0.5  # 差ベクトルのノルム
    if norm < 300:  # 近すぎるときは慣性で動く
        return current_xy
    # ノルムが√50になるように正規化する
    return diff_x / norm * 50**0.5, diff_y / norm * 50**0.5


def main():
    pg.display.set_caption("逃げろ！こうかとん")
    screen = pg.display.set_mode((WIDTH, HEIGHT))
    bg_img = pg.image.load("fig/pg_bg.jpg")    
    kk_imgs = get_kk_imgs()
    kk_img = kk_imgs[(0, 0)]
    kk_rct = kk_img.get_rect()
    kk_rct.center = 300, 200
    bb_imgs, bb_accs = init_bb_imgs()
    bb_rct = bb_imgs[0].get_rect()
    bb_rct.centerx = random.randint(0, WIDTH)
    bb_rct.centery = random.randint(0, HEIGHT)
    vx, vy = +5, +5  #爆弾の速度
    clock = pg.time.Clock()
    tmr = 0
    while True:
        for event in pg.event.get():
            if event.type == pg.QUIT: 
                return
        screen.blit(bg_img, [0, 0]) 
        if kk_rct.colliderect(bb_rct):
            gameover(screen)  # ゲームオーバー画面を表示
            return

        key_lst = pg.key.get_pressed()
        sum_mv = [0, 0]
        for key, mv in DELTA.items():
            if key_lst[key]:
               sum_mv[0] += mv[0]
               sum_mv[1] += mv[1]
        kk_img = kk_imgs[tuple(sum_mv)]  # 移動方向に合った画像
        kk_rct.move_ip(sum_mv)
        if check_bound(kk_rct) != (True, True):
            kk_rct.move_ip(-sum_mv[0], -sum_mv[1])  
        screen.blit(kk_img, kk_rct)
        vx, vy = calc_orientation(bb_rct, kk_rct, (vx, vy))
        idx = min(tmr//500, 9)  # 500フレームごとに段階が上がる（最大9）
        bb_img = bb_imgs[idx]
        bb_rct.width = bb_img.get_rect().width  # 大きさ更新
        bb_rct.height = bb_img.get_rect().height
        avx = vx*bb_accs[idx]
        avy = vy*bb_accs[idx]
        bb_rct.move_ip(avx, avy)
        yoko, tate = check_bound(bb_rct)
        if not yoko:  # 横にはみ出たら
            vx *= -1
        if not tate:  # 縦にはみ出たら
            vy *= -1
        screen.blit(bb_img, bb_rct)
        screen.blit(bb_img, bb_rct)
        pg.display.update()
        tmr += 1
        clock.tick(50)


if __name__ == "__main__":
    pg.init()
    main()
    pg.quit()
    sys.exit()
