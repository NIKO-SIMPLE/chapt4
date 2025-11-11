import face_recognition  
import cv2
from ament_index_python.packages import get_package_share_directory #获取功能包share目录的绝对路径
import os

def main():
    #获取图片真实路径
    default_image_path=os.path.join(get_package_share_directory('demo_python_service'),'resource/default.jpg')
    print(f"路径：{default_image_path}")
    image=cv2.imread(default_image_path)
    face_locations=face_recognition.face_locations(image,1,'hog')
    for top,right,bottom,left in face_locations:
        cv2.rectangle(image,(left,top),(right,bottom),(255,0,0),4)
    cv2.imshow("Face_detetion",image)
    cv2.waitKey(0)
