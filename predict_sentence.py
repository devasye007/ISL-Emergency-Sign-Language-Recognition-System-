import cv2
import mediapipe as mp
import numpy as np
from tensorflow.keras.models import load_model
import subprocess
import time

model = load_model("isl_model.h5")

labels = [
"call_ambulance",
"call_police",
"fire_emergency",
"i_am_in_pain",
"i_need_water",
"please_help_me",
"women_help",
"family_help"
]

messages_en = {
"call_ambulance":"Calling ambulance please help",
"call_police":"Calling police please help",
"fire_emergency":"Fire emergency please help",
"i_am_in_pain":"I am in pain please help me",
"i_need_water":"I need water",
"please_help_me":"Please help me",
"women_help":"I need help",
"family_help":"Calling family member please help"
}

messages_hi = {
"call_ambulance":"कृपया एम्बुलेंस बुलाइए",
"call_police":"कृपया पुलिस बुलाइए",
"fire_emergency":"आग लग गई है",
"i_am_in_pain":"मुझे दर्द हो रहा है कृपया मदद कीजिए",
"i_need_water":"मुझे पानी चाहिए",
"please_help_me":"कृपया मेरी मदद कीजिए",
"women_help":"मुझे मदद चाहिए",
"family_help":"परिवार को कॉल किया जा रहा है"
}

messages_ta = {
"call_ambulance":"அம்புலன்ஸ் அழைக்கவும்",
"call_police":"போலீஸை அழைக்கவும்",
"fire_emergency":"தீ விபத்து ஏற்பட்டுள்ளது",
"i_am_in_pain":"எனக்கு வலி இருக்கிறது உதவுங்கள்",
"i_need_water":"எனக்கு தண்ணீர் வேண்டும்",
"please_help_me":"தயவு செய்து உதவுங்கள்",
"women_help":"எனக்கு உதவி வேண்டும்",
"family_help":"குடும்பத்தினரை அழைக்கவும்"
}

helplines = {
"call_ambulance":"102",
"call_police":"100",
"fire_emergency":"101",
"women_help":"1091"
}

family_number = "+91 9876543210"

language = "en"

mp_hands = mp.solutions.hands
mp_draw = mp.solutions.drawing_utils

cap = cv2.VideoCapture(0)

voice_process = None
last_sentence = None

stable_sentence = None
detect_start = None

CONFIRM_TIME = 2

with mp_hands.Hands(
static_image_mode=False,
max_num_hands=2,
min_detection_confidence=0.7,
min_tracking_confidence=0.7
) as hands:

    while True:

        ret, frame = cap.read()
        frame = cv2.flip(frame,1)

        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        result = hands.process(rgb)

        all_landmarks = []

        if result.multi_hand_landmarks:

            for hand_landmarks in result.multi_hand_landmarks:

                points = []

                for lm in hand_landmarks.landmark:
                    points.extend([lm.x,lm.y,lm.z])

                all_landmarks.extend(points)

                mp_draw.draw_landmarks(frame,hand_landmarks,mp_hands.HAND_CONNECTIONS)

        sentence = None

        if len(all_landmarks) == 63:
            all_landmarks.extend([0]*63)

        if len(all_landmarks) == 126:

            data = np.array(all_landmarks).reshape(1,126)

            pred = model.predict(data,verbose=0)

            class_id = np.argmax(pred)
            confidence = pred[0][class_id]

            if confidence > 0.25:
                sentence = labels[class_id]

        if sentence:

            if sentence != stable_sentence:
                stable_sentence = sentence
                detect_start = time.time()

            elif time.time() - detect_start > CONFIRM_TIME:

                if sentence != last_sentence:

                    if voice_process:
                        voice_process.kill()

                    if language == "en":
                        text = messages_en[sentence]
                    elif language == "hi":
                        text = messages_hi[sentence]
                    else:
                        text = messages_ta[sentence]

                    voice_process = subprocess.Popen(
                        ["python","speaker.py",text,language]
                    )

                    last_sentence = sentence

        display = sentence if sentence else "Detecting..."

        cv2.putText(frame,display,(20,50),
        cv2.FONT_HERSHEY_SIMPLEX,1,(0,255,0),2)

        if sentence in helplines:

            cv2.putText(frame,
            f"Helpline: {helplines[sentence]}",
            (20,100),
            cv2.FONT_HERSHEY_SIMPLEX,
            1,
            (0,0,255),
            3)

        if sentence == "family_help":

            cv2.putText(frame,
            f"Calling Family: {family_number}",
            (20,140),
            cv2.FONT_HERSHEY_SIMPLEX,
            1,
            (255,0,0),
            3)

        cv2.imshow("ISL Emergency System",frame)

        key = cv2.waitKey(1) & 0xFF

        if key == ord('q'):

            if voice_process:
                voice_process.kill()

            break

        if key == ord('e'):
            language = "en"

        if key == ord('h'):
            language = "hi"

        if key == ord('t'):
            language = "ta"

cap.release()
cv2.destroyAllWindows()