import rclpy
from rclpy.node import Node
from chap4_interfaces.srv import FaceDetector
"""
sensor_msgs/Image image #人脸图像
---
int32 number
float32 use_time
int32[] top
int32[] right
int32[] bottom
int32[] left
"""
import face_recognition  
import cv2
from ament_index_python.packages import get_package_share_directory #获取功能包share目录的绝对路径
import os
from cv_bridge import CvBridge
import time
from rcl_interfaces.msg import SetParametersResult

class FaceDetrctorNode(Node):
    def __init__(self):
        super().__init__('face_detect_node')
        self.service=self.create_service(FaceDetector,'face_detector',self.detect_face_callback)
        self.brige=CvBridge()
        self.declare_parameter("number_of_times_to_upsample",1)
        self.declare_parameter("model","hog")
        #从参数服务器获取最新参数值
        self.number_of_times_to_upsample=self.get_parameter("number_of_times_to_upsample").value
        self.model=self.get_parameter("model").value
        self.default_image_path=os.path.join(get_package_share_directory('demo_python_service'),'resource/default.jpg')
        self.get_logger().info(f"服务启动")
        self.add_on_set_parameters_callback(self.parameters_set_callback)
        #设置节点自身参数
        #self.set_parameters([rclpy.Parameter("model",rclpy.Parameter.Type.STRING,'cnn')])
    
    #用途：接受参数 输入：参数 输出：接受状态，默认为正确
    def parameters_set_callback(self,parameters):
        for parameter in parameters:
            self.get_logger().info(f"参数：{parameter.name},值：{parameter.value}")
            if parameter.name == "number_of_times_to_upsample":
                self.number_of_times_to_upsample=parameter.value
                self.get_logger().info(f"节点内部变量已更新为：{self.number_of_times_to_upsample}")
            if parameter.name == "model":
                self.model=parameter.value
                self.get_logger().info(f"节点内部model变量已更新为：{self.model}")   
        return SetParametersResult(successful=True)

    #用途：作为服务器的回调函数，处理图像 输入：自定义接口的图像 输出：自定义接口的输出，详情见import部分
    def detect_face_callback(self,request,response):
        if request.image.data:
            cv_image=self.brige.imgmsg_to_cv2(request.image)
        else:
            cv_image=cv2.imread(self.default_image_path)
            self.get_logger().info(f"使用默认")

        #已经获取到cv2图像，开始处理
        start_time=time.time()
        self.get_logger().info(f"开始处理图象")
        face_locations=face_recognition.face_locations(cv_image,self.number_of_times_to_upsample,self.model)

        #开始打包response
        response.use_time=time.time()-start_time
        response.number=len(face_locations)
        for top,right,bottom,left in face_locations:
            response.top.append(top)
            response.right.append(right)
            response.bottom.append(bottom)
            response.left.append(left)

        return response #需要返回response


def main():
    rclpy.init()
    node = FaceDetrctorNode()
    rclpy.spin(node)
    rclpy.shutdown()
