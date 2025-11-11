import rclpy
from rclpy.node import Node
from chap4_interfaces.srv import FaceDetector
import face_recognition  
import cv2
from ament_index_python.packages import get_package_share_directory #获取功能包share目录的绝对路径
import os
from cv_bridge import CvBridge
import time
from rcl_interfaces.srv import SetParameters
from rcl_interfaces.msg import Parameter,ParameterValue,ParameterType
"""
# A list of parameters to set.
Parameter[] parameters
        string name
        ParameterValue value
                uint8 type
                bool bool_value
                int64 integer_value
                float64 double_value
                string string_value
                byte[] byte_array_value
                bool[] bool_array_value
                int64[] integer_array_value
                float64[] double_array_value
                string[] string_array_value

---
# Indicates whether setting each parameter succeeded or not and why.
SetParametersResult[] results
        bool successful
        string reason
"""
class FaceDetrctorClientNode(Node):
    def __init__(self):
        super().__init__('face_detect_client_node')
        self.bridge=CvBridge()
        self.default_image_path=os.path.join(get_package_share_directory('demo_python_service'),'resource/test1.jpg')
        self.get_logger().info(f"客户端启动")
        self.client=self.create_client(FaceDetector,"face_detector")
        self.image=cv2.imread(self.default_image_path)

    #用途：构造请求并发送给服务端 无输入输出
    def send_request(self):
        #1. 判断服务端是否在线
        while self.client.wait_for_service(timeout_sec=1.0) is False:
            self.get_logger().info(f"等待服务端上线")
        #2. 构造Request 
        request=FaceDetector.Request()
        request.image=self.bridge.cv2_to_imgmsg(self.image)
        #3发送请求并等待处理完成
        future=self.client.call_async(request)#future并没有响应结果，需等待服务端处理完成后才有结果
        #while not future.done():
        #    time.sleep(1.0) #线程睡了，future.done()将不再更新
        #rclpy.spin_until_future_complete(self,future) #等待服务端返回响应
        #response = future.result()
        #self.get_logger().info(f"接收到响应，共{response.number}张脸，耗时{response.use_time}s")
        #self.show_response(response)
        def call_back(request_future):
            response=request_future.result()
            self.get_logger().info(f"接收到响应，共{response.number}张脸，耗时{response.use_time}s")
            #self.show_response(response)

        future.add_done_callback(call_back)

    #用途：给服务端传递参数，并接受回复 输入：参数 ，准确地说是参数列表 输出：服务器给的响应 参数消息接口见import
    def call_set_parameters(self,parameters):
        #1. 创建客户端，等服务器
        update_param=self.create_client(SetParameters,"/face_detect_node/set_parameters")
        while update_param.wait_for_service(timeout_sec=1.0) is False:
            self.get_logger().info(f"等待服务端上线")
        #2. 创建request
        request=SetParameters.Request()
        request.parameters=parameters
        #3 异步调用，等待结果
        future=update_param.call_async(request)
        rclpy.spin_until_future_complete(self,future) #等待服务端返回响应
        response = future.result()
        return response
    
    #用途：调用all_set_parameters，并且显示服务器返回的response 输入：参数值 无输出
    def update_detect_model(self,model='hog'):
        #1. 创建参数对象
        param=Parameter()
        param.name="model" #参数名
        #2. 赋值
        new_model_value=ParameterValue() 
        new_model_value.string_value = model #参数值
        new_model_value.type=ParameterType.PARAMETER_STRING #参数数据类型
        param.value=new_model_value
        #3 请求更新参数
        response = self.call_set_parameters([param])
        for result in response.results:
            self.get_logger().info(f"结果：{result.successful},{result.reason}")

    #用途：显示人脸 输入：人脸四个顶点位置
    def show_response(self,response):
        for i in range(response.number):
            top=response.top[i]
            right=response.right[i]
            bottom=response.bottom[i]
            left=response.left[i]
            cv2.rectangle(self.image,(left,top),(right,bottom),(255,0,0),4)
        cv2.imshow("result",self.image)
        cv2.waitKey(0) #阻塞，会导致spin不能运行

    
def main():
    rclpy.init()
    node = FaceDetrctorClientNode()
    node.update_detect_model("hog")
    node.send_request()
    node.update_detect_model("cnn")
    node.send_request()
    rclpy.spin(node)
    rclpy.shutdown()