#include "rclcpp/rclcpp.hpp"
#include "chap4_interfaces/srv/patrol.hpp"
#include "chrono"
#include <ctime>
#include "rcl_interfaces/msg/parameter.hpp"
#include "rcl_interfaces/msg/parameter_value.hpp"
#include "rcl_interfaces/msg/parameter_type.hpp"
#include "rcl_interfaces/srv/set_parameters.hpp"

using SetP=rcl_interfaces::srv::SetParameters;
using namespace std::chrono_literals;
using Patrol=chap4_interfaces::srv::Patrol;

class PatrolClient : public rclcpp::Node
{
private:
    rclcpp::TimerBase::SharedPtr timer;
    rclcpp::Client<Patrol>::SharedPtr  patrol_client;
public:
    PatrolClient() : Node("Patrol_client"){
        srand(time(NULL));
        patrol_client=this->create_client<Patrol>("patrol");
        timer=this->create_wall_timer(10s,[&]()->void
            {
                while(!this->patrol_client->wait_for_service(1s))
                {
                    if(!rclcpp::ok())
                    {
                        RCLCPP_ERROR(this->get_logger(),"等待服务器中rclcpp挂掉了");
                        return;
                    }
                    RCLCPP_INFO(this->get_logger(),"等待服务器中");
                    
                }
                auto request=std::make_shared<Patrol::Request>();
                request->target_x=rand()%15;
                request->target_y=rand()%15;
                RCLCPP_INFO(this->get_logger(),"准备好目标点%f,%f",request->target_x,request->target_y);
                this->patrol_client->async_send_request(request,[&](rclcpp::Client<Patrol>::SharedFuture result_future)->void
                    {   
                        auto response=result_future.get();
                        if(response->result==Patrol::Response::SUCCESS)
                        {
                            RCLCPP_INFO(this->get_logger(),"成功");
                        }
                        else RCLCPP_INFO(this->get_logger(),"失败");
                    }
            );
            }
        );
    }

    //创建客户端发送请求返回结果
    std::shared_ptr<SetP::Response> call_set_parameters(rcl_interfaces::msg::Parameter &parameter)
    {
        //1.创建客户端等服务
        auto param_client=this->create_client<SetP>("/turtle_circle/set_parameters");
        while(!this->patrol_client->wait_for_service(1s))
        {
            if(!rclcpp::ok())
            {
                RCLCPP_ERROR(this->get_logger(),"等待服务器中rclcpp挂掉了");
                    return nullptr;
            }
            RCLCPP_INFO(this->get_logger(),"等待服务器中");
                    
        }
        //2.构造请求对象
        auto request=std::make_shared<SetP::Request>();
        request->parameters.push_back(parameter);
        //3. 等待返回结果
        auto future=param_client->async_send_request(request);
        rclcpp::spin_until_future_complete(this->get_node_base_interface(),future);
        auto response = future.get();
        return response;
    }

    //更新参数k
    void update_server_param_k(double k)
    {
        //1. 创建参数对象
        auto param=rcl_interfaces::msg::Parameter();
        param.name="k";
        //2. 创建参数值
        auto param_value=rcl_interfaces::msg::ParameterValue();
        param_value.type=rcl_interfaces::msg::ParameterType::PARAMETER_DOUBLE;
        param_value.double_value=k;
        param.value=param_value;
        //3.请求更新参数并处理；
        auto response=call_set_parameters(param);
        if(response==nullptr){
            RCLCPP_WARN(this->get_logger(),"FAILURE");
            return;
        }
        else{
            for(auto result:response->results){
                if(result.successful){
                    RCLCPP_INFO(this->get_logger(),"成功，k已修改为%f",k);
                }
                else{
                    RCLCPP_WARN(this->get_logger(),"失败，原因为%s",result.reason.c_str());
                }
            }
        }

    }   
};

int main(int argc,char **argv)
{
    rclcpp::init(argc,argv);
    auto node=std::make_shared<PatrolClient>();
    node->update_server_param_k(4.0);
    rclcpp::spin(node);
    rclcpp::shutdown();
    return 0;
}