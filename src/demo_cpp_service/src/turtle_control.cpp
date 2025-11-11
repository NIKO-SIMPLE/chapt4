#include "rclcpp/rclcpp.hpp"
#include "geometry_msgs/msg/twist.hpp"
#include "turtlesim/msg/pose.hpp"
#include "chrono"
#include "chap4_interfaces/srv/patrol.hpp"
#include "rcl_interfaces/msg/set_parameters_result.hpp"

using namespace std::chrono_literals;
using Patrol=chap4_interfaces::srv::Patrol;
using SetParametersResult=rcl_interfaces::msg::SetParametersResult;

class TurtleControl : public rclcpp::Node
{
private:
    OnSetParametersCallbackHandle::SharedPtr parameter_callback_handle;
    rclcpp::Service<Patrol>::SharedPtr patrol_service_;
    rclcpp::Publisher<geometry_msgs::msg::Twist>::SharedPtr publisher_;
    rclcpp::Subscription<turtlesim::msg::Pose>::SharedPtr subscription_;
    double target_x_{1.0};
    double target_y_{1.0};
    double k_{1.0};
    double max_speed_{3.0};


    void on_pose_received(const turtlesim::msg::Pose::SharedPtr pose){
        /*
        msg.linear.x=1.0;
        msg.angular.z=0.5;
        publisher_->publish(msg);*/


        //1.获取当前位置
        auto current_x=pose->x;
        auto current_y=pose->y;
        RCLCPP_INFO(get_logger(),"当前x：%f，y：%f",current_x,current_y);

        //2.计算距离差和角度差
        auto distance = std::sqrt((target_x_-current_x)*(target_x_-current_x)+(target_y_-current_y)*(target_y_-current_y));
        auto angle = std::atan2(target_y_-current_y,target_x_-current_x)-pose->theta;
        auto msg=geometry_msgs::msg::Twist();
        //3.控制策略
        if(distance>0.1){
            if(fabs(angle)>0.2){
                msg.angular.z=fabs(angle);
            }
            else{
                msg.linear.x=std::min(k_*distance,max_speed_);
            }
        }

        publisher_->publish(msg);

    }
public:
    explicit TurtleControl(const std::string &node_name):Node(node_name)//禁止隐式类型转换
    //此时不再允许TurtleCircle t="node"
    {   
        this->declare_parameter("k",1.0);
        this->declare_parameter("max_speed",1.0);
        this->get_parameter("k",this->k_);
        this->get_parameter("max_speed",this->max_speed_);
        //代码里主动改变参数
        //this->set_parameter(rclcpp::Parameter("k",2.0));
        parameter_callback_handle=this->add_on_set_parameters_callback(
            [&](const std::vector<rclcpp::Parameter> & parameters)->SetParametersResult{
                SetParametersResult result;
                result.successful = true;
                for (const auto & parameter : parameters) {
                    /*if (!some_condition) {
                        result.successful = false;
                        result.reason = "the reason it could not be allowed";
                    }*/
                    RCLCPP_INFO(this->get_logger(),"更新参数%s：%f",parameter.get_name().c_str(),parameter.as_double());
                    if(parameter.get_name()=="k"){
                        this->k_=parameter.as_double();
                    }
                    if(parameter.get_name()=="max_speed"){
                        this->max_speed_=parameter.as_double();
                    }
                }
                return result;
            }
        );
        patrol_service_=this->create_service<Patrol>("patrol",
            [&](const Patrol::Request::SharedPtr request,Patrol::Response::SharedPtr response)->
            void{
                if(request->target_x>0&&request->target_x<12.0f&&request->target_y>0&&request->target_y<12.0f){
                    this->target_x_=request->target_x;
                    this->target_y_=request->target_y;
                    response->result=Patrol::Response::SUCCESS;
                }
                else{
                    response->result=Patrol::Response::FAIL;
                }
            }
        );

        publisher_=this->create_publisher<geometry_msgs::msg::Twist>("/turtle1/cmd_vel",10);
        subscription_=this->create_subscription<turtlesim::msg::Pose>("/turtle1/pose",10,std::bind(&TurtleControl::on_pose_received,this,std::placeholders::_1));
        //timer_=this->create_wall_timer(1000ms,std::bind(&TurtleControl::timer_callback,this));

    }
};

int main(int argc,char **argv)
{
    rclcpp::init(argc,argv);
    auto node=std::make_shared<TurtleControl>("turtle_circle");
    rclcpp::spin(node);
    rclcpp::shutdown();
    return 0;
}