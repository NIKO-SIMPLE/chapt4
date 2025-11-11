import rclpy
from rclpy.node import Node
from rcl_interfaces.msg import ParameterDescriptor

class TestParamNode(Node):
    def __init__(self):
        super().__init__('test_param_node')
        # 注册参数并初始化（默认值设为1）
        self.number_of_times_to_upsample = 1
        self.declare_parameter(
            'number_of_times_to_upsample',
            self.number_of_times_to_upsample
        )
        # 定时打印内部变量值（每2秒一次）
        self.timer = self.create_timer(2.0, self.print_internal_value)

    def print_internal_value(self):
        # 打印节点内部维护的变量值
        self.get_logger().info(f"节点内部值：{self.number_of_times_to_upsample}")

def main():
    rclpy.init()
    node = TestParamNode()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()
