import launch
import launch_ros

def generate_launch_description():
    """声明launch参数,必须使用关键字参数"""
    action_declare_arg_background_g=launch.actions.DeclareLaunchArgument('launch_arg_background_g',default_value="150")

    "“”产生launch描述"""
    action_node_turtle_sim=launch_ros.actions.Node(
        package="turtlesim",
        executable="turtlesim_node",
        #传递参数"""
        parameters=[{'background_g':launch.substitutions.LaunchConfiguration('launch_arg_background_g',default="150")}],
        output="screen",
    )
    action_node_turtlr_control=launch_ros.actions.Node(
        package="demo_cpp_service",
        executable="turtle_control",
        output="screen",
    )
    action_node_patrol_client=launch_ros.actions.Node(
        package="demo_cpp_service",
        executable="patrol_client",
        output="both",
    )
    return launch.LaunchDescription([
        action_declare_arg_background_g,
        action_node_turtle_sim,
        action_node_turtlr_control,
        action_node_patrol_client
    ])
