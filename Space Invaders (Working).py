from cmu_graphics import *
import random, math

def clamp(value, minValue, maxValue):
    return max(minValue, min(value, maxValue))

def onAppStart(app):
    app.width, app.height = 1200, 800

    # Player
    app.shipX, app.shipY = app.width/2, app.height - 80
    app.shipSpeed = 10

    # Bullets
    app.bullets = []
    app.bulletSpeed = 15
    app.fireCooldown = 0

    # Score / Waves
    app.score = 0
    app.level = 1
    app.maxLevel = 9999
    app.levelIntroTimer = 90

    # Power-ups
    app.shield = False
    app.rapidFire = False
    app.tripleShot = False
    app.shieldTimer = 0
    app.rapidFireTimer = 0
    app.tripleShotTimer = 0

    app.powerUps = []
    app.powerUpFallSpeed = 3

    # Enemy bullets
    app.enemyBullets = []
    app.enemyBulletSpeed = 6

    app.hoverPhase = 0

    # Sounds
    try:
        app.shootSound = Sound('shoot.wav')
        app.explosionSound = Sound('explosion.wav')
        app.powerSound = Sound('powerup.wav')
    except:
        app.shootSound = app.explosionSound = app.powerSound = None

    app.boss = None
    app.gameState = 'play'

    setupLevel(app)

def setupLevel(app):
    app.bullets.clear()
    app.enemyBullets.clear()
    app.powerUps.clear()
    app.fireCooldown = 0
    app.boss = None

    lvl = app.level
    isBossWave = (lvl % 3 == 0)

    if not isBossWave:
        app.shield = False
        app.rapidFire = False
        app.tripleShot = False
        app.shieldTimer = 0
        app.rapidFireTimer = 0
        app.tripleShotTimer = 0

    app.alienCols = 8
    app.alienRows = min(6, 1 + lvl // 2)
    app.alienStep = 4 + lvl * 0.8
    app.alienDir = 1

    if lvl % 3 == 0:
        app.aliens = []
        app.boss = {
            'x': app.width/2,
            'y': 120,
            'hp': 25 + (lvl//3) * 20,
            'dir': 1,
            'speed': 4 + (lvl//3),
            'shootRate': 0.03 + lvl * 0.002
        }
    else:
        app.aliens = []
        createAliens(app)

    app.levelIntroTimer = 90
    app.hoverPhase = 0

def createAliens(app):
    marginX, marginY = 120, 80
    spacingX, spacingY = 100, 70
    for r in range(app.alienRows):
        for c in range(app.alienCols):
            x = marginX + c * spacingX
            y = marginY + r * spacingY
            app.aliens.append({'x': x, 'y': y, 'alive': True, 'type': r % 3})

def redrawAll(app):
    drawRect(0, 0, app.width, app.height, fill='black')

    if app.gameState == 'play':
        drawLabel(f'Score: {app.score}', 100, 30, fill='white', size=24, bold=True)
        drawLabel(f'Wave: {app.level}', app.width - 120, 30, fill='white', size=24, bold=True)

        yoff = 40
        if app.shield:
            drawLabel(f"SHIELD ({app.shieldTimer//60}s)", app.width/2, yoff, fill='cyan', size=18, bold=True); yoff+=20
        if app.rapidFire:
            drawLabel(f"RAPID FIRE ({app.rapidFireTimer//60}s)", app.width/2, yoff, fill='yellow', size=18, bold=True); yoff+=20
        if app.tripleShot:
            drawLabel(f"TRIPLE SHOT ({app.tripleShotTimer//60}s)", app.width/2, yoff, fill='orange', size=18); yoff+=20

        if app.levelIntroTimer > 0:
            label = 'BOSS FIGHT!' if app.boss else f'WAVE {app.level}'
            drawLabel(label, app.width/2, app.height/2, size=64, fill='gold', bold=True)

        drawSpaceship(app, app.shipX, app.shipY)

        for b in app.bullets:
            drawRect(b['x']-2, b['y'], 4, 15, fill='yellow')

        for b in app.enemyBullets:
            drawRect(b['x']-3, b['y'], 6, 16, fill='red')

        for alien in app.aliens:
            if alien['alive']:
                drawAlien(alien, app.hoverPhase)

        if app.boss:
            drawBoss(app.boss)

        # -------- NEW POWER-UP ICONS --------
        for p in app.powerUps:
            x, y = p['x'], p['y']

            if p['type'] == 'shield':
                drawPolygon(
                    x, y-12,
                    x-12, y,
                    x, y+14,
                    x+12, y,
                    fill=gradient('cyan','deepskyblue','blue', start='top'),
                    border='white', borderWidth=2
                )

            elif p['type'] == 'rapid':
                drawRect(x-12, y-6, 24, 4, fill='yellow')
                drawRect(x-10, y-1, 20, 4, fill='gold')
                drawRect(x-8,  y+4, 16, 4, fill='orange')

            elif p['type'] == 'triple':
                drawPolygon(x, y-12, x-6, y, x+6, y,
                            fill=gradient('orange','red','darkorange', start='top'))
                drawPolygon(x-10, y+5, x-16, y+17, x-4, y+17,
                            fill=gradient('orange','red','darkorange', start='top'))
                drawPolygon(x+10, y+5, x+4, y+17, x+16, y+17,
                            fill=gradient('orange','red','darkorange', start='top'))
        # ------------------------------------

    elif app.gameState == 'win':
        drawLabel("YOU WIN!", app.width/2, app.height/2 - 40, size=80, fill='gold', bold=True)
        drawLabel(f"Final Score: {app.score}", app.width/2, app.height/2 + 20, size=40, fill='white')
        drawLabel("Press 'R' to Play Again", app.width/2, app.height/2 + 80, size=30, fill='lightgreen')

    elif app.gameState == 'lose':
        drawLabel("GAME OVER", app.width/2, app.height/2 - 40, size=80, fill='red', bold=True)
        drawLabel(f"Final Score: {app.score}", app.width/2, app.height/2 + 20, size=40, fill='white')
        drawLabel("Press 'R' to Restart Wave", app.width/2, app.height/2 + 80, size=30, fill='orange')

def drawSpaceship(app, x, y):
    # Body (fuselage)
    drawPolygon(
        x, y-35,
        x-14, y,
        x+14, y,
        fill=gradient('silver','lightgray','gray', start='top'),
        border='white', borderWidth=2
    )

    # Cockpit
    drawOval(x, y-18, 22, 12, fill=gradient('deepskyblue','navy',start='top'))

    # Wings
    drawPolygon(x-30, y+4, x-10, y-6, x-10, y+10,
                fill=gradient('gray','silver','lightgray',start='left'))
    drawPolygon(x+30, y+4, x+10, y-6, x+10, y+10,
                fill=gradient('gray','silver','lightgray',start='right'))

    # Engines
    drawCircle(x-12, y+6, 6, fill=gradient('orange','red','darkred',start='top'))
    drawCircle(x+12, y+6, 6, fill=gradient('orange','red','darkred',start='top'))

    if app.shield:
        drawCircle(x, y-10, 42, fill=None, border='cyan', borderWidth=3)

def drawAlien(alien, phase):
    x, y = alien['x'], alien['y']
    t = alien['type']

    if t == 0: hoverY = y + math.sin(phase + x*0.05)*5
    elif t == 1: hoverY = y + math.sin(phase*2 + x*0.1)*8
    else: hoverY = y + math.sin(phase*3 + y*0.05)*3

    if t==0: fill = gradient('teal','aqua','mediumturquoise',start='top')
    elif t==1: fill = gradient('purple','violet','indigo',start='top')
    else: fill = gradient('limegreen','lime','green',start='top')

    drawPolygon(x-25,hoverY,x,hoverY-20,x+25,hoverY,fill=fill)

def drawBoss(boss):
    x, y, hp = boss['x'], boss['y'], boss['hp']
    drawRect(x-80, y-40, 160, 80,
             fill=gradient('crimson','red','darkred',start='top'),
             border='white', borderWidth=3)
    drawLabel(f"HP: {hp}", x, y+60, fill='white', size=22, bold=True)

def onStep(app):
    if app.gameState != 'play':
        return

    app.hoverPhase += 0.08

    if app.levelIntroTimer > 0:
        app.levelIntroTimer -= 1
        return

    for attr, timerName in [('shield','shieldTimer'),
                            ('rapidFire','rapidFireTimer'),
                            ('tripleShot','tripleShotTimer')]:

        if app.boss:
            continue

        if getattr(app,attr):
            setattr(app,timerName,getattr(app,timerName)-1)
            if getattr(app,timerName) <= 0:
                setattr(app,attr,False)

    if app.boss:
        moveBoss(app)
        enemiesShoot(app)
        checkBossCollisions(app)
    else:
        moveAliens(app)
        enemiesShoot(app)
        checkCollisions(app)

    for b in app.bullets:
        b['y'] -= app.bulletSpeed
    app.bullets[:] = [b for b in app.bullets if b['y'] > -10]

    for eb in app.enemyBullets:
        eb['y'] += app.enemyBulletSpeed
    app.enemyBullets[:] = [eb for eb in app.enemyBullets if eb['y'] < app.height + 20]

    updatePowerUps(app)

    if app.fireCooldown > 0:
        app.fireCooldown -= 1

    if (not app.boss) and all(not a['alive'] for a in app.aliens):
        app.level += 1
        setupLevel(app)

def moveAliens(app):
    edgeHit=False
    for alien in app.aliens:
        if alien['alive']:
            alien['x']+=app.alienDir*app.alienStep*0.2
            if alien['x']<40 or alien['x']>app.width-40:
                edgeHit=True
    if edgeHit:
        app.alienDir*=-1
        for alien in app.aliens:
            alien['y']+=18

def moveBoss(app):
    b = app.boss
    b['x'] += b['dir'] * b['speed']

    if b['x'] < 120 or b['x'] > app.width - 120:
        b['dir'] *= -1

    if random.random() < b['shootRate']:
        app.enemyBullets.append({
            'x': b['x'] + random.randint(-60,60),
            'y': b['y'] + 40
        })

def enemiesShoot(app):
    if app.boss:
        return

    shooters=[a for a in app.aliens if a['alive']]

    if shooters and random.random() < 0.01 + 0.01 * app.level:
        a=random.choice(shooters)
        app.enemyBullets.append({'x':a['x'],'y':a['y']+20})

def dropPowerUp(app, x, y):
    r=random.random()
    if r<0.2:   p='triple'
    elif r<0.4: p='rapid'
    elif r<0.55:p='shield'
    else: return
    app.powerUps.append({'type':p,'x':x,'y':y})
    if app.powerSound: app.powerSound.play()

def updatePowerUps(app):
    for p in list(app.powerUps):
        p['y'] += app.powerUpFallSpeed
        if p['y'] > app.height:
            app.powerUps.remove(p)
            continue
        if abs(p['x'] - app.shipX) < 35 and abs(p['y'] - app.shipY) < 35:
            if p['type']=='shield':
                app.shield=True; app.shieldTimer=480
            if p['type']=='rapid':
                app.rapidFire=True; app.rapidFireTimer=480
            if p['type']=='triple':
                app.tripleShot=True; app.tripleShotTimer=480
            app.powerUps.remove(p)
            if app.powerSound: app.powerSound.play()

def checkCollisions(app):
    for b in list(app.bullets):
        for alien in app.aliens:
            if alien['alive'] and abs(b['x']-alien['x'])<28 and abs(b['y']-alien['y'])<22:
                alien['alive']=False
                app.score+=10
                dropPowerUp(app, alien['x'], alien['y'])
                if app.explosionSound: app.explosionSound.play()
                app.bullets.remove(b)
                break

    for eb in list(app.enemyBullets):
        if abs(eb['x']-app.shipX)<30 and abs(eb['y']-app.shipY)<25:
            app.enemyBullets.remove(eb)
            if app.shield:
                app.shield=False
                app.shieldTimer=0
            else:
                app.gameState = 'lose'
            break

def checkBossCollisions(app):
    for b in list(app.bullets):
        bx, by = b['x'], b['y']
        x, y = app.boss['x'], app.boss['y']

        if abs(bx-x) < 90 and abs(by-y) < 50:
            app.boss['hp'] -= 1
            app.bullets.remove(b)
            if app.explosionSound: app.explosionSound.play()

            if app.boss['hp'] <= 0:
                app.score += 500
                app.boss = None
                app.level += 1
                setupLevel(app)
            break

    for eb in list(app.enemyBullets):
        if abs(eb['x'] - app.shipX) < 30 and abs(eb['y'] - app.shipY) < 25:
            app.enemyBullets.remove(eb)

            if app.shield:
                app.shield = False
                app.shieldTimer = 0
            else:
                app.gameState = 'lose'
            break

def onKeyHold(app, keys):
    if app.gameState != 'play': return
    if 'left' in keys: app.shipX-=app.shipSpeed
    if 'right' in keys: app.shipX+=app.shipSpeed
    app.shipX=clamp(app.shipX,40,app.width-40)

def onKeyPress(app,key):
    if key.lower() == 'r' and app.gameState in ('win','lose'):
        app.score = 0
        app.level = 1
        app.gameState = 'play'

        app.shield = False
        app.rapidFire = False
        app.tripleShot = False
        app.shieldTimer = 0
        app.rapidFireTimer = 0
        app.tripleShotTimer = 0

        setupLevel(app)
        return

    if app.gameState != 'play': return
    if app.levelIntroTimer>0: return

    if key=='space' and app.fireCooldown<=0:
        if app.tripleShot:
            app.bullets+=[
                {'x':app.shipX-15,'y':app.shipY-30},
                {'x':app.shipX,'y':app.shipY-30},
                {'x':app.shipX+15,'y':app.shipY-30}]
        else:
            app.bullets.append({'x':app.shipX,'y':app.shipY-30})
        app.fireCooldown = 6 if app.rapidFire else 15
        if app.shootSound: app.shootSound.play()

runApp()
