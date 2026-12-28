# Face Attendance on Raspberry Pi

Register people, take a group photo and see who is present. Uses the pretrained
YuNet (detection) and SFace (recognition) models from OpenCV Zoo. No training needed.

## Hardware
Raspberry Pi 4 (4 GB) with a Pi Camera or USB webcam.

## Get the code
On the Pi, with internet (replace YOUR-USERNAME):

    deactivate 2>/dev/null
    cd ~
    git clone https://github.com/YOUR-USERNAME/face-attendance-pi.git
    cd face-attendance-pi

## Run in this order
Connect the camera with the Pi powered off. Run everything from this folder.

**1. Set up (once)**: this project has its own environment in `.venv`

    sudo apt install -y python3-venv python3-picamera2
    python3 -m venv --system-site-packages .venv
    source .venv/bin/activate
    pip install -r requirements.txt

In every new terminal, go to this folder and run `source .venv/bin/activate`.
`--system-site-packages` lets it use the Pi's own hardware libraries.

**2. Test the camera**

    python tests/test_1_camera.py

**3. Test the models** (needs internet the first time)

    python tests/test_2_models.py

**4. Register people**

    python register.py

**5. Take the group photo**

    python recognize.py

Type q to quit either script.

## Live view
Both scripts print a link such as `http://192.168.1.20:8000`. Open it in the browser on your
computer to see the camera, the names on each face and the roll call. Keep typing in the SSH terminal.

If the link does not open, send it through SSH instead. On your computer, run:

    ssh -L 8000:localhost:8000 YOUR-PI-USER@YOUR-PI-HOSTNAME.local

Run the script in that session and open http://localhost:8000.

## Privacy
Ask permission before registering anyone. Face data stays in `data/`, is not committed
to Git, and should be deleted after the event. While a script runs, anyone on the same network can watch the live video and view the photos.
It can miss or misname people, so it is a demo, not an official attendance system.

## Switching to the other project
Each project has its own `.venv`. Stop the running script, then:

    deactivate
    cd ~/predictive-maintenance-pi
    source .venv/bin/activate

Set up the other project once first, using its README.

## Updating to the latest code

    cd ~/face-attendance-pi
    git pull

