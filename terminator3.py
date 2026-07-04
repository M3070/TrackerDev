# Small square flight plan
# Velocity vectors
# test code for MAV_FRAME_OFFSET_NED
# test code for the real pixhawk hardware

# Greyed out codes that will generate windows as it is precenting program to 
# Set speed to 5m/s
# need to adjust HSV values to target orange



from __future__ import print_function
from dronekit import connect, VehicleMode, LocationGlobal, LocationGlobalRelative
from pymavlink import mautil # Needed for command message definitions
import time
import math

from picamera2.encoders import import H264Encoder
import cv2
import numpy as np
from picamera2 import Picamera2
import time

# Connect to the Vehicle
#vehicle = connect('tcp:192.168.0.126:5762', wait_ready=True)

# Connect to the Vehicle pixhawk. Verify telem2 of pixhawk is also 57600
vehicle = connect('/dev/serial0', wait_ready=True, baud=57600)

def send_ned_velocity(velocity_x, velocity_y, velocity_z):
    msg = vehicle.message_factory.set_position_target_local_ned_encode(
        0,          # time_boot_ms (not used)
        0, 0,       # target system, target component
        mavutil.mavlink.MAV_FRAME_BODY_OFFSET_NED, # frame
        0b0000111111000111, # type_mask (only speeds enabled)
        0, 0, 0,    # x, y, z positions (not used)
        velocity_x, velocity_y, velocity_z, # x, y, z velocity in m/s
        0, 0, 0,    # x, y, z acceleration (not supported yet, ignored in GCS_Mavlink)
        0, 0)       # yaw, yaw_rate (not supported yet, ignored in GCS_Mavlink)
    
    vehicle.send_mavlink(msg)

picam2=Picamera2()

def onTrack1(val):
    global hueLow
    hueLow=val
    print('Hue Low',hueLow)

def onTrack2(val):
    global hueHigh
    hueHigh=val
    print('Hue High',hueHigh)

def onTrack3(val):
    global satLow
    satLow=val
    print('Sat Low',satLow)

def onTrack4(val):
    global satHigh
    satHigh=val
    print('Sat High',satHigh)

def onTrack5(val):
    pass # Truncated at bottom of image 3, placeholder to prevent syntax errors

dispW=832
dispH=624
pos=(30,60)
font=cv2.FONT_HERSHEY_SIMPLEX
height=1.5
myColor=(0,255,0)
weight=3

velocity_x=0 # Forward and backward
velocity_y=0 # Left and right
velocity_z=0 # Down and up

#cv2.namedWindow('myTracker')
#cv2.createTrackbar('Hue Low','myTracker',1,179,onTrack1)
#cv2.createTrackbar('Hue High','myTracker',131,179,onTrack2)
#cv2.createTrackbar('Sat Low','myTracker',233,255,onTrack3)
#cv2.createTrackbar('Sat High','myTracker',255,255,onTrack4)
#cv2.createTrackbar('Val Low','myTracker',115,255,onTrack5)
#cv2.createTrackbar('Val High','myTracker',255,255,onTrack6)

picam2.preview_configuration.main.size=(dispW,dispH)
picam2.preview_configuration.main.format="RGB888"
picam2.preview_configuration.controls.FrameRate=30
picam2.preview_configuration.align()
picam2.configure("preview")
picam2.start()

fps=0
encoder = H264Encoder(bitrate=10000000)
output = "test.h264"
picam2.start_recording(encoder, output)

while True:
    tStart=time.time()
    frame= picam2.capture_array()
    
    # cv2.putText(frame,str(int(fps))+' FPS',pos,font,height,myColor,weight)
    # lowerBound=np.array([hueLow,satLow,valLow])
    # upperBound=np.array([hueHigh,satHigh,valHigh])
    lowerBound=np.array([1,201,80])
    upperBound=np.array([179,255,218])
    
    frameHSV=cv2.cvtColor(frame,cv2.COLOR_BGR2HSV)
    myMask=cv2.inRange(frameHSV,lowerBound,upperBound)
    myMaskSmall=cv2.resize(myMask,(int(dispW/2),int(dispH/2)))
    myObject=cv2.bitwise_and(frame, frame, mask=myMask)
    myObjectSmall=cv2.resize(myObject,(int(dispW/2),int(dispH/2)))
    
    contours, junk = cv2.findContours(myMask,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_SIMPLE)
    if len(contours)>0:
        contours=sorted(contours, key=lambda x:cv2.contourArea(x),reverse=True)
        # cv2.drawContours(frame,contours,0,(255,0,0),3)
        contour=contours[0]
        x,y,w,h=cv2.boundingRect(contour)
        cv2.rectangle(frame,(x,y),(x+w,y+h),(0,255,0),3)
        
        error=(x+w/2)-dispW/2
        if error>10:
            velocity_y=+1
            send_ned_velocity(5,velocity_y,0)
        if error<10:  # Note: You may want to check if this should be error < -10
            velocity_y=-1
            send_ned_velocity(5,velocity_y,0)
            
    # cv2.imshow('my Mask',myMaskSmall)
    # cv2.imshow('My Object',myObjectSmall)
    # cv2.imshow("Camera", frame)
    
    if cv2.waitKey(1)==ord('q'):
        break
    tEnd=time.time()
    loopTime=tEnd-tStart
    fps=.9*fps + .1*(1/loopTime)
    # print(int(fps))

#cv2.destroyAllWindows()
picam2.stop_recording()



