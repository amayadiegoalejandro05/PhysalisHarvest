from setuptools import setup

name = 'robot_vision_xyz'
setup(
    name=name, version='0.1.0', packages=[name],
    tests_require=['pytest'],
    data_files=[
        ('share/ament_index/resource_index/packages', ['resource/' + name]),
        ('share/' + name, ['package.xml']),
    ],
    entry_points={'console_scripts': [
        'xyz_publisher = robot_vision_xyz.transport:publisher',
        'xyz_receiver = robot_vision_xyz.transport:receiver',
    ]},
)
