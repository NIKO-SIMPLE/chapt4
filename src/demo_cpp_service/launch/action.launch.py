import launch
import launch_ros
from ament_index_python.packages import get_package_share_directory

def generate_launch_description():

    action_declare_arg_start_rqt=launch.actions.DeclareLaunchArgument('begin_rqt',default_value="false")
    #传参传的是'begin_rqt'
    start_rqt=launch.substitutions.LaunchConfiguration("begin_rqt",default="false")
    #action1:include other launch in this launch
    multisim_launch_path=[get_package_share_directory("turtlesim"),"/launch","/multisim.launch.py"]
    action_include_launch=launch.actions.IncludeLaunchDescription(
        launch.launch_description_sources.PythonLaunchDescriptionSource(
            multisim_launch_path
        )
    )

    #action2:print data
    action_log_info=launch.actions.LogInfo(msg=str(multisim_launch_path))

    #action3: execute launch,infact,命令行
    action_topic_list=launch.actions.ExecuteProcess(
        condition=launch.conditions.IfCondition(start_rqt),
        cmd=["rqt"]
    )

    #action4: 组织动作成一组
    action_group_action=launch.actions.GroupAction(
        #action5: timer
        [
        launch.actions.TimerAction(period=2.0,actions=[action_include_launch]),
        launch.actions.TimerAction(period=4.0,actions=[action_topic_list])
        ]
    )


    return launch.LaunchDescription([
        action_log_info,
        action_group_action,
    ])