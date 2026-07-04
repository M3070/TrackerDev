opencv-python==4.6.0.66

git clone https://github.com/dronekit/dronekit-python

# i want to use pymavlink instead as dronekit it outdated

sudo python setup.py install

# test with import dronekit

# he used some ready code and modified it. Oryginal is in terminator3.py

cd /etc/systemd/system
sudo nano terminator.service

/#

[Unit]
Description=terminator

[Service]
ExecStart=/home/$USER/Desktop/endgame.sh
Environment=XAUTHORITY=/home/$USER/.Xauthority
Environment=DISPLAY=:0.0

[Install]
WantedBy=multi-user.targer

#/


# SIM TEST --- CRITICAL BEFORE FLIGHT

dronekit-sitl copter

./QGroundControl.AppImage

# use TCP 127.0.0.1:5760

# now you can run couple scenarios

# A - SITL -> you run your code on PC with webcam and see if drone changes path. just on QGC

# B - HITL -> you connect PI via network and run python code on PI



