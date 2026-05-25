from cmu_graphics import *
import math

# --- MODEL ---

class Ball:
    def __init__(self, x, y, color, number, isCue=False):
        self.x, self.y = x, y
        self.radius = 11
        self.color = color
        self.number = number
        self.isCue = isCue
        self.dx, self.dy = 0, 0
        self.friction = 0.982
        self.visible = True
        #(AI: gemini,partly
        if isCue: self.ballType = 'cue'
        elif number == 8: self.ballType = 'black'
        elif 1 <= number <= 7: self.ballType = 'solid'
        else: self.ballType = 'stripe'

    def move(self, app):
        if not self.visible: return
        self.x += self.dx
        self.y += self.dy
        self.dx *= self.friction
        self.dy *= self.friction
        if abs(self.dx) < 0.15: self.dx = 0
        if abs(self.dy) < 0.15: self.dy = 0

# canvas size
def onAppStart(app):
    app.width = 800
    app.height = 600
    app.tableTop = 40
    app.tableHeight = 420
    app.margin = 35
    
    # Interaction State
    app.isAiming = False
    app.mouseX, app.mouseY = 0, 0
    app.maxPowerDist = 180 
    
    # AI, Pocket Locations (top-left,top-mid,top-right,top-left,bottom-left,bottom-mid,bottom-right)
    m, t = app.margin, app.tableTop
    app.pockets = [
        (m, m+t), (app.width//2, m+t), (app.width-m, m+t),
        (m, app.tableHeight-m+t), (app.width//2, app.tableHeight-m+t), 
        (app.width-m, app.tableHeight-m+t)
    ]
    
    # tracker if correct ball sunk
    app.correctBallSunk = False 
    app.gameOver = False
    app.winner = None
    
    #menu setup
    app.screen = 'start'
    app.menuBackgroundurl = 'menuBackground.png'

    
    #reset game
    resetGame(app)


def resetGame(app):
    app.balls = []
    app.cueBall = Ball(600, 240, 'white', 0, isCue=True)
    app.balls.append(app.cueBall)
    
    # reset game after gameis Over
    app.gameOver = False
    app.winner = None

    # Physics/Logic State
    app.currentPlayer = 1
    app.solidsLeft = 7
    app.stripesLeft = 7
    app.p1Group = None # Can be 'solid' or 'stripe', depending on first ball sunk
    app.p2Group = None
    app.isTurnInProgress = False
    app.ballSunkThisTurn = False
    app.foulOccurred = False
    app.foulMessage = ""
    
    # initial ball position (AI: gemini),exmp code
    poolColors = [None, 'yellow', 'blue', 'red', 'purple', 'orange', 'green', 'maroon', 
                  'black', 'yellow', 'blue', 'red', 'purple', 'orange', 'green', 'maroon']
    rackOrder = [1, 9, 2, 10, 8, 3, 11, 7, 14, 4, 12, 5, 13, 6, 15]
    
    startX, startY = 220, 240
    count = 0
    for col in range(5):
        for row in range(col + 1):
            num = rackOrder[count]
            bx = startX - (col * 20)
            by = startY - (col * 11.5) + (row * 23)
            app.balls.append(Ball(bx, by, poolColors[num], num))
            count += 1
# demo with help of gemini
def demo(app, condition):
    resetGame(app)
    for i in range(1,len(app.balls)):
        app.balls[i].visible = False
        app.balls[i].dx = 0
        app.balls[i].dy = 0
    app.cueBall.dx = 0
    app.cueBall.dy = 0
    
    m,t=app.margin, app.tableTop
    
    if condition == 'win':
        app.p1Group = 'solid'
        app.solidsLeft = 0
        app.currentPlayer = 1
        blackB = app.balls[5]
        blackB.visible = True
        blackB.x = 740
        blackB.y =400
        
        app.cueBall.x = app.width//2
        app.cueBall.y = app.height//2
    
    elif condition == 'turnFlow':
        app.currentPlayer = 1
        targetOne = app.balls[1]
        targetOne.visible = True
        targetOne.x = 740
        targetOne.y =410
        
        targetTwo = app.balls[2]
        targetTwo.visible = True
        targetTwo.x = 740
        targetTwo.y =100
        
        app.cueBall.x = app.width//2
        app.cueBall.y = app.height//2
# --- CONTROLLER ---

def onMousePress(app, mouseX, mouseY):
    if app.screen == 'start':
        if 300<mouseX<500 and 250 <mouseY<300:
            app.screen = 'playing'
    elif app.screen == 'playing':
        if app.gameOver: return # Logic gate to stop gameplay
        if all(b.dx == 0 and b.dy == 0 for b in app.balls if b.visible):
            if distance(mouseX, mouseY, app.cueBall.x, app.cueBall.y) < 50:
                app.isAiming = True
                app.foulOccurred = False
                app.foulMessage = ""

def onMouseDrag(app, mouseX, mouseY):
    app.mouseX, app.mouseY = mouseX, mouseY

def onMouseRelease(app, mouseX, mouseY):
    if app.isAiming:
        # define input force/velocity and calculate the power pass by hitting depending on the distance from curball
        dx, dy = app.cueBall.x - mouseX, app.cueBall.y - mouseY
        dist = math.sqrt(dx**2 + dy**2)
        if dist > 5:
            angle = math.atan2(dy, dx)
            power = min(dist / app.maxPowerDist, 1.0) * 28
            app.cueBall.dx, app.cueBall.dy = math.cos(angle)*power, math.sin(angle)*power
            # effective lock the table, as it is processing the ball move
            app.isTurnInProgress = True
            app.ballSunkThisTurn = False
            app.correctBallSunk = False
        app.isAiming = False

def onStep(app):
    #menu, game not start
    if app.screen=='start': return
    
    #game start
    movingBalls = [b for b in app.balls if b.visible]
    for b in movingBalls:
        b.move(app)
        checkWallCollisions(app, b)
        checkPockets(app)
        
    for i in range(len(movingBalls)):
        for j in range(i + 1, len(movingBalls)):
            if distance(movingBalls[i].x, movingBalls[i].y, movingBalls[j].x, movingBalls[j].y) < 22:
                resolveCollision(movingBalls[i], movingBalls[j])

    # AI: End of turn logic
    if app.isTurnInProgress and all(b.dx == 0 and b.dy == 0 for b in app.balls if b.visible):
        # Switch turns if:
        # 1. No ball was sunk at all
        # 2. Only the WRONG balls were sunk
        # 3. A foul occurred
        if not app.correctBallSunk or app.foulOccurred:
            app.currentPlayer = 2 if app.currentPlayer == 1 else 1
        
        # Reset trackers for next turn
        app.isTurnInProgress = False
        app.correctBallSunk = False 
        app.ballSunkThisTurn = False

def checkWallCollisions(app, b):
    m, t = app.margin, app.tableTop
    if b.x - b.radius < m:
        b.dx *= -0.9
        b.x = m + b.radius
    elif b.x + b.radius > app.width - m:
        b.dx *= -0.9
        b.x = app.width - m - b.radius
    if b.y - b.radius < m + t:
        b.dy *= -0.9
        b.y = m + t + b.radius
    elif b.y + b.radius > app.tableHeight - m + t:
        b.dy *= -0.9
        b.y = app.tableHeight - m + t - b.radius

#AI-assisted, exempt code
def checkPockets(app):
    for b in app.balls:
        if not b.visible: continue
        for px, py in app.pockets:
            if distance(b.x, b.y, px, py) < 25:
                if b.isCue:
                    b.x, b.y, b.dx, b.dy = 600, 240, 0, 0
                    app.foulOccurred = True
                    app.foulMessage = "FOUL: CUE BALL SUNK"
                elif b.ballType == 'black':
                    b.visible = False
                    app.gameOver = True
                    
                    # Determine win or loss
                    # If P1 pockets the 8-ball and has 0 solids left, they win.
                    if app.currentPlayer == 1:
                        p1Group = app.p1Group
                        ballsLeft = app.solidsLeft if p1Group == 'solid' else app.stripesLeft
                        if ballsLeft == 0:
                            app.winner = 1
                        else: # Illegal 8-ball pocketing
                            app.winner = 2
                    else:
                        p2Group = app.p2Group
                        ballsLeft = app.stripesLeft if p2Group == 'stripe' else app.solidsLeft
                        if ballsLeft == 0:
                            app.winner = 2
                        else: # Illegal 8-ball pocketing
                            app.winner = 1
                else:
                    b.visible = False
                    app.ballSunkThisTurn = True
                    
                    # Logic for turn continuation
                    currentGroup = app.p1Group if app.currentPlayer == 1 else app.p2Group
                    
                    # If groups aren't assigned yet, any ball (except 8) counts
                    if currentGroup == None:
                        if b.ballType in ['solid', 'stripe']:
                            assignGroups(app, b.ballType)
                            app.correctBallSunk = True
                    # If groups ARE assigned, check if it matches the player's group
                    elif b.ballType == currentGroup:
                        app.correctBallSunk = True
                    
                    # Update counts
                    if b.ballType == 'solid': app.solidsLeft -= 1
                    elif b.ballType == 'stripe': app.stripesLeft -= 1

def assignGroups(app, sunkType):
    if app.currentPlayer == 1:
        app.p1Group = sunkType
        app.p2Group = 'stripe' if sunkType == 'solid' else 'solid'
    else:
        app.p2Group = sunkType
        app.p1Group = 'stripe' if sunkType == 'solid' else 'solid'

def resolveCollision(b1, b2):
    nx, ny = b2.x - b1.x, b2.y - b1.y
    dist = math.sqrt(nx**2 + ny**2)
    if dist == 0: return
    nx /= dist; ny /= dist
    v1n, v2n = (b1.dx * nx + b1.dy * ny), (b2.dx * nx + b2.dy * ny)
    if v1n - v2n > 0:
        relVel = v1n - v2n
        b1.dx -= relVel * nx; b1.dy -= relVel * ny
        b2.dx += relVel * nx; b2.dy += relVel * ny

def onKeyPress(app, key):
    if key == 'r': resetGame(app)
    #return to menu
    elif key == 'm': app.screen = 'start'
    #demo
    elif key == '1':
        demo(app,'win')
    elif key == '2':
        demo(app,'turnFlow')
    

def distance(x1, y1, x2, y2): return ((x1-x2)**2 + (y1-y2)**2)**0.5

# --- VIEW ---

# helper function for drawing balls
def drawPoolBall(b):
    if not b.visible: return
    if b.ballType == 'stripe':
        drawCircle(b.x, b.y, b.radius, fill='white', border='black', borderWidth=0.5)
        drawCircle(b.x, b.y, b.radius * 0.7, fill=b.color)
    else:
        drawCircle(b.x, b.y, b.radius, fill=b.color, border='black', borderWidth=0.5)
    if not b.isCue:
        labelColor = 'white' if b.color in ['black', 'blue', 'maroon'] and b.ballType != 'stripe' else 'black'
        drawLabel(b.number, b.x, b.y, size=9, fill=labelColor, bold=True)

def redrawAll(app):
    if app.screen == 'start':
        drawMenu(app)
    else:
        drawGrame(app)
# menu design
def drawMenu(app):
    drawImage(app.menuBackgroundurl,0,0)
    # drawRect(0, 0, app.width, app.height, fill='black')
    drawLabel('8-Ball Billiards', app.width//2,app.height//4,fill='white',size = 50, bold = True)
    drawLabel('Instruction', app.width//2,370,fill='yellow',size = 30, bold = True)
    #instruction board
    yOffset = 400
    instructions =['1. Hit START button to start the game.', 
                    '2. Click and drag Cue Ball to aim and power up.',
                    '3. First ball sink assigns to your group(solids/Stripes).',
                    '4.Sink your group, then the 8-Ball to win!',
                    '5.Foul: sinking the Cue Ball ends your turn.',
                    '6.WARNING: sinking the 8-ball before your group loses the game.',
                    '7. Press R to restart game; press M to return to menu',
                            ]
    for instruction in instructions:
        drawLabel(instruction, app.width//2, yOffset, size = 25, align = 'center', fill = 'white')
        yOffset +=30
    # draw start button
    drawRect(app.width//2-100,250, 200, 50, fill='red')
    drawLabel('START', app.width//2,275,size = 40)
    

def drawGrame(app):
    drawRect(0, 0, app.width, app.height, fill=rgb(45, 45, 45))
    drawRect(app.margin, app.margin + app.tableTop, app.width - 2*app.margin, 
             app.tableHeight - 2*app.margin, fill=rgb(35, 35, 35), border='grey', borderWidth=3)
    for px, py in app.pockets: drawCircle(px, py, 26, fill='black')

    # HUD Turn Indicatorm
    pColor = 'gold' if app.currentPlayer == 1 else 'deepSkyBlue'
    drawRect(app.width//2 - 60, 8, 120, 25, fill=pColor, border='white')
    drawLabel(f"PLAYER {app.currentPlayer} TURN", app.width//2, 20, bold=True, size=12)

    # Aiming Visuals
    if app.isAiming:
        dist = distance(app.cueBall.x, app.cueBall.y, app.mouseX, app.mouseY)
        angle = math.atan2(app.cueBall.y - app.mouseY, app.cueBall.x - app.mouseX)
        projX = app.cueBall.x + math.cos(angle) * 300
        projY = app.cueBall.y + math.sin(angle) * 300
        drawLine(app.cueBall.x, app.cueBall.y, projX, projY, fill='white', opacity=40, dashes=True)
        stickEndX = app.cueBall.x - math.cos(angle) * (20 + dist/3)
        stickEndY = app.cueBall.y - math.sin(angle) * (20 + dist/3)
        drawLine(app.mouseX, app.mouseY, stickEndX, stickEndY, fill='burlyWood', lineWidth=4)
        pPerc = min(dist / app.maxPowerDist, 1.0)
        drawRect(app.width//2 - 100, 480, 200, 8, fill=None, border='white', borderWidth=1)
        if pPerc>0:
            drawRect(app.width//2 - 100, 480, 200 * pPerc, 8, fill='red')
        drawLabel('Power',app.width//2, 470,size = 20, fill = 'red')

    for b in app.balls: drawPoolBall(b)
    
    # Progress Bar Footer
    drawRect(0, 500, app.width, 100, fill=rgb(35, 35, 35))
    
    
    #  Player 1 Label;gemini
    p1Label = f"P1 ({app.p1Group}s) Left: " if app.p1Group else "P1 (Groups Open): "
    p1Count = (app.solidsLeft if app.p1Group == 'solid' else app.stripesLeft) if app.p1Group else 7
    p1Color = 'gold' if app.currentPlayer == 1 else 'grey'
    drawLabel(f"{p1Label}{p1Count}", 40, 530, fill=p1Color, size=20, align='left', bold=True)
    
    # Player 2 Label
    p2Label = f"P2 ({app.p2Group}s) Left: " if app.p2Group else "P2 (Groups Open): "
   # Player 2 Label
    p2Label = f"P2 ({app.p2Group}s) Left: " if app.p2Group else "P2 (Groups Open): "
    p2Count = (app.stripesLeft if app.p2Group == 'stripe' else app.solidsLeft) if app.p2Group else 7
    p2Color = 'deepSkyBlue' if app.currentPlayer == 2 else 'grey'
    drawLabel(f"{p2Label}{p2Count}", 760, 530, fill=p2Color, size=20, align='right', bold=True)
    
    
    
    # # Ball Tracker; all gemini 
    # for i in range(1, 16):
    #     b = app.balls[i]
    #     opacity = 100 if b.visible else 15
    #     xPos = 180 + (i-1)*25 
    #     if b.ballType == 'stripe':
    #         drawCircle(xPos, 570, 8, fill='white', opacity=opacity)
    #         drawCircle(xPos, 570, 5, fill=b.color, opacity=opacity)
    #     else:
    #         drawCircle(xPos, 570, 8, fill=b.color, opacity=opacity)
    #     # Draw the numbers on ball
    #     # Logic: White text for dark balls, Black text for light balls
    #     # For stripes, the color is in the middle, so we force black/white contrast
    #     if b.ballType == 'stripe':
    #         labelColor = 'black' # Stripes always have white base, so black text is best
    #     else:
    #         labelColor = 'white' if b.color in ['black', 'blue', 'maroon', 'purple'] else 'black'
            
    #     drawLabel(b.number, xPos, 570, size=6, fill=labelColor, bold=True, opacity=opacity)

    if app.foulOccurred: drawLabel(app.foulMessage, 400, 465, fill='fireBrick', bold=True)

    if app.gameOver:
        # Draw semi-transparent overlay
        drawRect(0, 0, app.width, app.height, fill='black', opacity=60)
        drawLabel("GAME OVER", app.width//2, app.height//2 - 40, 
                  fill='white', size=50, bold=True)
        
        winnerColor = 'gold' if app.winner == 1 else 'deepSkyBlue'
        drawLabel(f"PLAYER {app.winner} WINS!", app.width//2, app.height//2 + 20, 
                  fill=winnerColor, size=30, bold=True)
        
        drawLabel("Press 'R' to Play Again or Press 'M' to return to menu", app.width//2, app.height//2 + 70, 
                  fill='white', size=20)

def main():
    runApp()

main()
