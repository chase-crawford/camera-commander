# Mouseless Computer

### Video Demo:  https://youtu.be/2gS86YW8HKE

### TL;DR Description:
#### My program allows the user to use their computer without using their mouse, make gestures, and work the computer through their camera.

### Video Setup and Beginning of Mediapipe
#### The main power of my program comes from the hand tracking. I used OpenCV to get the video feed and MediaPipe to do mose of the base hand tracking. Using this, I was able to quickly set up a video feed that displayed the hands with their landmarks, or key points. After this, I programmed a way to check if a hand's fingers were open or closed through some distance comparison and tangent work. I also got the orientation of the hand y calculating the slope between the wrist and the middle finger base landmark so that I can know the direction of the hand.

### Gestures
#### Gestures are symbols or literal gestures made with you hand that the program can recognize. The program recognizes such using the open status of each finger, the hand it is taken from, and the orientation of said hand. I decided to use this instead of machine learning because I am not at all comfortable with machine learning or TensorFlow and it felt WAY too out of scope or big for this project that was already growing hefty. Anyhow, these gestures can includes actions such as the thumbs up, peace sign, and pointing. Since I could tell whether or not a person was doing a gesture, I could make the program do specific actions when they are used. As an example, you can point in any direction and the video feed will move in that direction. You can also take a screenshot by making a frame out of your hands.

### Event Boxes
#### Once I managed to get the position of the hands on the screen, I came up with a solid idea: Event Boxes. These EventBoxes could wait until they were entered by a hand and execute some function when such happens. This led me to my mouse movement mechanic, where moving your hand within a "screen" EventBox will move the mouse. Most of this screen work was used with pyautogui, which allowed me to also make clicking, dragging, etc. Now that the user could move the mouse, they could navigate the computer without needing to worry about their mouse. Therefore, you could play Angry Birds with your hands or surf Youtube with no clicks of any physical buttons!

### Retrospect
#### This felt like a good place to stop, as I had implemented a very strong foundation to build upon with some very depthful mechanics. As I move forward, I would like to revisit this project at some point. Some things I want to add are greater computer functionalities with the hands, Machine Learning to figure out gestures, smoothing in the mouse movement, etc. I just do not have the skills or time to accomplish this as of now.

### Final Thoughts
#### In all, I really enjoyed this project and what I got to do with it. It was a major step in the lens of computer vision and what can be done with it. I am excited to see where it takes me.
