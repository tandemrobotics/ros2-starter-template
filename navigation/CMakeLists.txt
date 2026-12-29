cmake_minimum_required(VERSION 3.16)
project(robot_navigation NONE)

find_package(ament_cmake REQUIRED)

install(PROGRAMS src/tsuru_lift_teleop.py DESTINATION lib/${PROJECT_NAME} RENAME tsuru_lift_teleop)

if(BUILD_TESTING)
  find_package(ament_lint_auto REQUIRED)
  ament_lint_auto_find_test_dependencies()
endif()

ament_package()
