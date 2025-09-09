import mediapipe as mp
import numpy as np
import cv2 as cv
import pyautogui as gui


class Rect():
    def __init__(self, x: int,y: int,w: int,h: int):
        self.x: int = x
        self.y: int = y
        self.w: int = w
        self.h: int = h

    def center(self) -> tuple:
        return (self.x + self.w/2, self.y + self.h/2)

    def top_left(self) -> tuple:
        return (self.x, self.y)

    def bottom_right(self) -> tuple:
        return (self.x+self.w, self.y+self.h)

class EventBox():
    triggered: bool = False
    def __init__(self, rect: Rect, events: list = [], color: tuple = (255,255,255), trigger_color: tuple = (0,0,255), border_width: int = 1) -> None:
        self.rect: Rect = rect
        self.color: tuple = color
        self.trigger_color: tuple = trigger_color
        self.border_width: int = border_width
        self.events: list = events

    def __init__(self, x:float, y:float, w:float, h:float, events:list=[], color:tuple=(255,255,255), trigger_color:tuple=(0,0,255), border_width:int=1) -> None:
        cam_x = int(x*cam.rect.w)
        cam_y = int(y*cam.rect.h)
        width = int(w*cam.rect.w)
        height = int(h*cam.rect.h)

        self.rect: Rect = Rect(cam_x,cam_y, width,height)
        self.color: tuple = color
        self.trigger_color: tuple = trigger_color
        self.border_width: int = border_width
        self.events: list = events

    def update(self, hands, handednesses: list[str], curr_gestures: list, cam) -> None:
        self.draw(cam.frame)

        if hands is None or handednesses is None: return

        for hand, handedness in zip(hands, handednesses):
            points = self.check_trigger_enter(hand)

            if points is None: return

            if hand.landmark[9] in points:
                for event in self.events:
                    event(self, hand, handedness, curr_gestures)

    def check_trigger_enter(self, hand) -> list:
        points: list = []

        if hand is None:
            self.triggered = False
            return None

        for point in hand.landmark:
            if not (self.rect.top_left()[0] < point.x*cam.get_width() < self.rect.bottom_right()[0]):
                continue
            if not (self.rect.top_left()[1] < point.y*cam.get_height() < self.rect.bottom_right()[1]):
                continue

            self.triggered = True
            points.append(point)

        if hand.landmark[9] not in points: self.triggered = False
        return points

    def draw(self, image, debug=False) -> None:
        tl: tuple = self.rect.top_left()
        br: tuple = self.rect.bottom_right()

        draw_color: tuple = self.color

        if self.triggered:
            draw_color = self.trigger_color

        cam.draw_rect(tl, br, draw_color, self.border_width)
        if debug:
            cam.add_text(str(tl[0])+", "+str(tl[1]), tl, scale=.5)
            cam.add_text(str(br[0])+", "+str(br[1]), br, scale=.5)

    def add_event(self, func) -> None:
        self.events.append(func)

    def remove_event(self, func) -> None:
        self.events.remove(func)


class Joint():
    def __init__(self, point, angle, finger) -> None:
        self.point = point
        self.angle = angle
        self.finger = finger

class Gesture():
    name = ""
    orientation = []
    statuses = []

    def __init__(self, name, orientation, statuses, hand=["left", "right"], extra_states = {}) -> None:
        self.name = name
        self.orientation = orientation
        self.statuses = statuses
        self.hand = hand
        self.extra_states = extra_states

    def check_for_match(self, orientation, statuses, handedness) -> bool:
        if orientation not in self.orientation:
            return False

        for x in range(len(statuses)):
            if self.statuses[x] != statuses[str(x+1)]:
                return False

        if handedness.lower() not in self.hand:
            return False

        return True

    def __str__(self) -> str:
        return self.name

class Camera():
    frame = None
    def __init__(self, index, width, height, window_name="video feed", x=100, y=100):
        self.camera = cv.VideoCapture(index)
        self.x = x
        self.y = y
        self.rect = Rect(x,y,width,height)
        self.name = window_name

        self.camera.set(cv.CAP_PROP_FRAME_WIDTH, width)
        self.camera.set(cv.CAP_PROP_FRAME_HEIGHT, height)

    def get_width(self) -> int:
        return self.camera.get(cv.CAP_PROP_FRAME_WIDTH)
    def get_height(self) -> int:
        return self.camera.get(cv.CAP_PROP_FRAME_HEIGHT)

    def get_next_frame(self):
        status, self.frame = self.camera.read()
        return status, self.frame

    def moveCamera(self, delta) -> None:
        self.x += delta[0]
        self.y += delta[1]
        cv.moveWindow("video feed", self.x, self.y)
        self.update_rect()
    def setCameraPos(self, x, y) -> None:
        self.x = x
        self.y = y
        cv.moveWindow("video feed", self.x, self.y)
        self.update_rect()

    def add_text(self, text: str, pos: tuple, color: tuple =(255,255,255), scale: float = 1) -> None:
       cv.putText(self.frame, text,
                  pos, cv.FONT_HERSHEY_SIMPLEX,
                  scale, color,
                  2, cv.LINE_AA)

    def draw_rect(self, tl, br, color, border_width=1) -> None:
        cv.rectangle(self.frame, tl, br, color, border_width)

    def convert_frame(self, enum):
        return cv.cvtColor(self.frame, enum)

    def flip_frame(self) -> None:
        '''Flips its frame. The frame will '''
        self.frame = cv.flip(self.frame, 1)

    def update_rect(self) -> None:
        '''Updates its Rect to reflect its own current attributes (x,y,w,h).'''

        self.rect = Rect(self.x, self.y, self.rect.w, self.rect.h)

    def show_frame(self) -> None:
        '''Shows its current frame using opencv's .imshow. The frame's name is its own name attribute.'''

        cv.imshow(self.name, self.frame)

'''
    NOTES: mp = mediapipe, ml = machine learning, tk = tkinter
    mediapip hand landmarks: https://mediapipe.readthedocs.io/en/latest/solutions/hands.html

'''
def main():
    # get screen dimensions
    resolution = gui.size()


    # Gesture testing
    global gestures

    gestures = [

        l_thumbs_up := Gesture("Left Thumbs Up", ["right", "left"],
                    [1,0,0,0,0], ["left"]),
        r_thumbs_up := Gesture("Right Thumbs Up", ["left", "right"],
                            [1,0,0,0,0], ["right"]),
        peace := Gesture("Peace Sign", ["up"],
                        [0,1,1,0,0]),
        middle_finger := Gesture("The Bird", ["up"],
                                [0,0,1,0,0]),
        left := Gesture("Point Left", ["left"],
                    [0,1,0,0,0]),
        right := Gesture("Point Right", ["right"],
                    [0,1,0,0,0]),
        up := Gesture("Point Up", ["up"],
                    [0,1,0,0,0]),
        down := Gesture("Point Down", ["down"],
                    [0,1,0,0,0]),
        click := Gesture("Click", ["up"],
                        [1,0,1,1,1], ["right"], extra_states={"clicking":False}),
        hang_ten := Gesture("Hang Ten", ["up"],
                        [1,0,0,0,1]),
        love := Gesture("Love", ["up"],
                    [1,1,0,0,1]),
        horns := Gesture("Horns", ["up"],
                        [0,1,0,0,1]),
        left_frame := Gesture("Left Frame", ["right"],
                            [1,1,0,0,0], ["left"], extra_states={"shot":False}),
        right_frame := Gesture("Right Frame", ["left"],
                            [1,1,0,0,0], ["right"], extra_states={"shot":False})
                            
    ]

    global cam
    cam = Camera(0, 600, 500, x=0, y=0)

    # package for mediapipe hand functionality
    hand_pkg = mp.solutions.hands
    draw_pkg = mp.solutions.drawing_utils
    hand_ml = hand_pkg.Hands()

    # event fields
    triggers: list[EventBox] = [
        #EventBox(Rect(10,10,100,300)),
        #EventBox(Rect(500,50,50,50)),
        #EventBox(Rect(350,350,200,50)),
        screen := EventBox(.5,.3,.5,.3, [move_mouse])
    ]

    while True:
        # read frame from camera
        status, _ = cam.get_next_frame()
        cam.flip_frame()

        # if failed to read frame -> exit
        if not status:
            print("ERROR: Could not read camera. Exiting...")
            exit()

        # get RGB frame, as cv gets BGR
        rgb = cam.convert_frame(cv.COLOR_BGR2RGB)

        # process RGB with mp hand ml
        hands = hand_ml.process(rgb)

        curr_gestures: list = []
        # if hand(s) are in camera -> output landmark info
        if hands.multi_hand_landmarks:
            for landmarks, handedness in zip(hands.multi_hand_landmarks, hands.multi_handedness):

                # get hand information
                angles: list[Joint] = get_finger_angles(landmarks)
                angle_statuses: list[bool] = get_open_angles(angles)
                orientation: str = get_orientation(landmarks)

                # check for a gesture from the hand
                for gesture in gestures:
                    l_r: str = handedness.classification[0].label

                    # if gesture found -> add gesture to currently used gestures list.
                    if gesture.check_for_match(orientation, angle_statuses, l_r):
                        curr_gestures.append(gesture)
                        check_for_window_move(gesture)

                # NOTE: In order to show img in cv camera, we use the BGR frame,
                # not the RGB. The RGB is for hand recognition.
                # draw hand landmarks to each hand
                draw_pkg.draw_landmarks(cam.frame, landmarks, hand_pkg.HAND_CONNECTIONS)

                # get wrist coordinates, add handedness label to each wrist
                wrist_coord = landmarks.landmark[0]
                wrist_coord_2d: list[int] = (int(wrist_coord.x*cam.get_width()), int(wrist_coord.y*cam.get_height()))
                cam.add_text(l_r+"\n"+str(wrist_coord_2d), wrist_coord_2d) # Debug

                # show angles of each finger
                display_finger_angles(angles)

        # draw each trigger field
        for trigger in triggers:
            trigger.update(hands.multi_hand_landmarks, hands.multi_handedness, curr_gestures, cam)

        # display each gesture name
        x = 30
        y = 30
        for gesture in curr_gestures:
            cam.add_text(gesture.name, (x,y))
            y += 35

        # check for gestures
            try_take_screenshot(curr_gestures)

        # show video frame to tk window
        cam.show_frame()

        # if user enters q, exit out of screen
        if cv.waitKey(5) == ord('q'):
            break


    cam.camera.release()
    cv.destroyAllWindows()

# Hand Orientation
def get_orientation(hand):
    '''Finds the orientation of a hand in space. Specifically, whichever way the hand is facing.

        Parameters:
            hand (Mediapipe hand): hand that will be evaluated for its orientation.

        Returns:
            orientation (string): Options include - left, right, up, down.
    '''

    zero = hand.landmark[0]
    nine = hand.landmark[9]

    m: float = get_slope(zero, nine)

    if m <= 1 and m >=0:
        if nine.x > zero.x:     return "right"
        else:                   return "left"

    if m>1:
        if nine.y < zero.y:     return "up"
        else:                   return "down"
def get_slope(zero, nine):
    '''Gets the slope of the line between hand landmarks 0 & 9. This is used to help find the orientation of the hand.

        Parameters:
            zero (NormalizedLandmark): landmark associated with the wrist, or bottom-middle of the hand.
            nine (NormalizedLandmark): landmark associated with the upper-middle of the palm.

        Returns:
            slope (float): tangent of the line between nine and zero.
    '''

    # to stop divide by zero errors
    if abs(nine.x - zero.x) < .05:
        return 1000000000

    return abs( (nine.y - zero.y) / (nine.x - zero.x) )

# Depreciated Open Finger Status Computation
def get_open_fingers(hand):
    '''DEPRECIATED. returns a bool list of open fingers using get_finger_open_status.'''
    open: dict[int,bool] = {}

    for finger in range(5):
        status: bool = get_finger_open_status(finger+1, hand)
        if finger != None:
            open[f'{finger+1}'] = status

    return open
def get_finger_open_status(finger: int, hand) -> bool:
    '''DEPRECIATED. gets the open status of the finger based off the distance between finger points.'''

    # if not a real finger, stop func
    if finger not in range(1,6):
        return None

    # get base index of the finger
    finger: int = 1 + 4*(finger-1)

    # get distance of base-to-tip and base-to-knuckle
    try:
        base = hand.landmark[finger]
        tip = hand.landmark[finger+3]
        knuckle = hand.landmark[finger+2]

        tip_dist: float = dist(base, tip)
        knuckle_dist: float = dist(base, knuckle)

        # if tip closer to base, return true. else, return false
        return abs(tip_dist) > abs(knuckle_dist)
    except:
        return None

# Open Finger Status Computation
def get_open_angles(angles: int, min_threshold:int=120, thumb_threshold:int=140):
    '''Evaluates a list of finger angles to be "open" or "closed". A finger is "open" if it is outstreched, and "closed" if it is more curled.

        Parameters:
            angles (array of ints): angles of each finger being checked.
            min_threshold (int): minimum angle required to be open. Only works for the pointer, middle, ring, and pinky finger.
            thumb_threshold (int): minimum angle required for the thumb to be open. Only works for the thumb.

        Returns:
            open (array of bools): array of booleans corresponding to whether each finger is open or not.
    '''

    open: dict[int,bool] = {}
    for joint in angles:
        status: bool = get_open_angle(joint, min_threshold, thumb_threshold)
        open[f'{joint.finger}'] = status

    return open
def get_open_angle(angle: int, min_threshold:int=120, thumb_threshold:int=140):
    '''Evaluates if the finger's angle is "open" or "closed". A finger is "open" if it is outstreched, and "closed" if it is more curled.

        Parameters:
            angle (int): angle of the finger being checked.
            min_threshold (int): minimum angle required to be open. Only works for the pointer, middle, ring, and pinky finger.
            thumb_threshold (int): minimum angle required for the thumb to be open. Only works for the thumb.

        Returns:
            open (bool): boolean corresponding to whether the finger is open or not.
    '''

    if angle.finger != 1:
        return angle.angle >= min_threshold
    return angle.angle >= thumb_threshold

# Math Funcs
def dist(a, b):
    '''Calculates the 2D distance between two NormalizedLandmark's points.

        Parameters:
            a (Mediapipe NormalizedLandmark): landmark from a hand located with .multi_hand_landmarks.
            b (Mediapipe NormalizedLandmark): landmark from a hand located with .multi_hand_landmarks.

        Returns:
            distance (float): distance between a & b.
    '''

    x: float = pow(b.x-a.x, 2)
    y: float = pow(b.y-a.y, 2)

    distance: float = pow(x + y, .5)

    return distance

# Finger Angles
def get_finger_angles(hand, joint_list: list[list[int]] = [[2,3,4], [5,6,7], [9,10,11], [13,14,15], [17,18,19]]):
    '''Gets the angle of a set of fingers via arctan.

        Parameters:
            hand (Mediapipe hand): mediapipe hand found via .multi_hand_landmarks
            joint_list (array of int-arrays): lists of integer arrays corresponding to mediapipe's landmark indexes. Each inner list corresponds to a finger joint.

        Returns:
            hand_angles (array of joints): list of joints found according to joint_list
    '''

    hand_angles: list[Joint] = []
    # for each joint to be calculated
    for joint in joint_list:
        # get each coord for the joint
        a: list[float] = np.array([hand.landmark[joint[0]].x, hand.landmark[joint[0]].y])
        b: list[float] = np.array([hand.landmark[joint[1]].x, hand.landmark[joint[1]].y])
        c: list[float] = np.array([hand.landmark[joint[2]].x, hand.landmark[joint[2]].y])

        # get angle of joint
        radians: float = np.arctan2(c[1] - b[1], c[0] - b[0]) - np.arctan2(a[1] - b[1], a[0] - b[0])
        angle: float = np.abs(radians * 180.0 / np.pi)

        # only get angles under 180
        if angle > 180:
            angle = 360-angle

        # add joint angle to hand arr
        finger: int = joint[1] // 4 + 1 # used to get exact finger number
        hand_angles.append(Joint(b, angle, finger))

    return hand_angles
def display_finger_angles(hand):
    '''Display the angles of a hand on an image.

        Parameters:
            image (MatLike): Image to add angles to.
            hand (array of Joints): Array of Joints to be displayed.
    '''

    for joint in hand:
        cam.add_text(str(round(joint.angle)), tuple(np.multiply(joint.point, [cam.get_width(), cam.get_height()]).astype(int)), color=(255,0,0), scale=.5)

# Gesture Finding
def check_for_gesture(name: str, gestures: list[Gesture]):
    '''Checks to see if a gesture is in a ist of Gestures

        Parameters:
            name (string): name of the Gesture you want to find.
            gestures (array of Gestures): what to compare name against.

        Returns:
            found (boolean): boolean for if the Gesture was found.
    '''

    for gesture in gestures:
        if gesture.name == name:
            return True
    return False
def find_gesture(name: str, gesture_list: list[Gesture]=None):
    '''Finds a gesture in list of Gestures. Automatically defaults to global list of gestures.

        Parameters:
            name (string): name of the Gesture you want to find.
            gesture_list (array of Gestures): array of Gestures to check.

        Returns:
            gesture (Gesture): Gesture object if item was found. Returns None if object was not found.
    '''

    # if no gesture passed, try and get it from the global gestures list
    if gesture_list is None:
        try:
            gesture_list = gestures
        except:
            return None

    # find passed gesture in list
    for gesture in gesture_list:
        if gesture.name == name:
            return gesture
    return None

# Gesture Events
def move_mouse(trigger: EventBox, hand, handedness:str, gesture_list:list[Gesture]):
    '''NOTE: EventBox trigger event. Moves mouse around user's display screen.

        Parameters:
            trigger (EventBox): Object that has been triggered.
            hand (Mediapipe hand): hand that activated trigger.
            handedness (string): handedness of hand. Can be "left" or "right".
            gesture_list (array of Gestures): Gestures that are currently being used.
    '''

    # get screen size
    screen_size: tuple[int] = gui.size()

    # get position of hand in opencv window
    hand_pos = hand.landmark[9]
    hand_pos: tuple[float] = (hand_pos.x*cam.rect.w, hand_pos.y*cam.rect.h)

    # get percentage of the hand's position relative to the event trigger
    ratio_x: float = (hand_pos[0]-trigger.rect.x)/trigger.rect.w
    ratio_y: float = (hand_pos[1]-trigger.rect.y)/trigger.rect.h
    fractional_pos: tuple[float] = (ratio_x,ratio_y)

    # get position of hand sized to the screen
    screen_pos: tuple[float] = (fractional_pos[0]*screen_size[0], fractional_pos[1]*screen_size[1])

    debug_pos: str = f"{screen_pos[0]:.2f}, {screen_pos[1]:.2f}"
    # add debug information
    frame_pos: tuple[int] = (int(hand_pos[0]), int(hand_pos[1]))
    cam.add_text(debug_pos, frame_pos)

    # move mouse to position on screen
    gui.moveTo(int(screen_pos[0]), int(screen_pos[1]), duration=0, _pause=False)

    # check if gesture is being performed
    # if gesture not in list, end func
    gest: Gesture = find_gesture("Click")
    if gest is None: return

    # if not clicking -> mouse-up, set clicking to false, and end func
    if not check_for_gesture("Click", gesture_list):
        gui.mouseUp(int(screen_pos[0]), int(screen_pos[1]), button="left", _pause=False)
        gest.extra_states["clicking"] = False
        return

    # if clicking -> update clicking status, mouse down
    if gest.extra_states["clicking"] == False:
        gui.mouseDown(int(screen_pos[0]), int(screen_pos[1]), button="left", _pause=False)
        gest.extra_states["clicking"] = True
def try_take_screenshot(curr_gestures:list[Gesture]):
    '''Takes a screenshot if the user makes a frame gesture with both hands. Specifically, Gestures "Left Frame" & "Right Frame" are checked for.

        Parameters:
            curr_gestures (array of Gestures): current list of used Gestures
    '''

    # Check if user has made left/right frame gestures
    left, right = find_gesture("Left Frame", curr_gestures), find_gesture("Right Frame", curr_gestures)
    if left is None or right is None:
        # access global gesture list and reset screenshot status
        left, right = find_gesture("Left Frame"), find_gesture("Right Frame")
        left.extra_states["shot"] = right.extra_states["shot"] = False
        return

    # if currently taking screenshot, pass
    if left.extra_states["shot"] or right.extra_states["shot"]:
        return

    # take screenshot. NOTE: Only works with a Mac.
    gui.hotkey(['command','shift','3'])
    left.extra_states["shot"] = right.extra_states["shot"] = True
def check_for_window_move(gesture:Gesture, distance:int=10):
    '''Checks for a pointing gesture and moves the screen in the according direction.

        Parameters:
            gesture (Gesture): the gesture to be checked for pointing.
            distance (int): distance at which the screen moves when it sees a pointing gesture.
    '''

    if "Point" not in gesture.name:
        return

    delta: list[int] = [0,0]

    if "up" in gesture.name.lower():
        delta[1] -= distance
    elif "down" in gesture.name.lower():
        delta[1] += distance
    elif "left" in gesture.name.lower():
        delta[0] -= distance
    else:
        delta[0] += distance

    cam.moveCamera(delta)


main()
