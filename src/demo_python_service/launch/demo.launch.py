import launch
import launch_ros

def generate_launch_description():
    "“”产生launch描述"""
    action_node_turtle_sim=launch_ros.actions.Node(
        package="turtlesim",
        executable="turtlesim_node",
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
        action_node_turtle_sim,
        action_node_turtlr_control,
        action_node_patrol_client
    ])
