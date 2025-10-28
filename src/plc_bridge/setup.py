from setuptools import setup
package_name = 'plc_bridge'
setup(
    name=package_name,
    version='0.0.1',
    packages=[package_name],
    data_files=[
        ('share/ament_index/resource_index/packages', ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
        ('share/' + package_name + '/launch', ['launch/plc_bridge.launch.py']),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='you',
    maintainer_email='you@example.com',
    description='Modbus/TCP to ROS2 bridge',
    license='Apache-2.0',
    entry_points={'console_scripts': ['bridge = plc_bridge.bridge_node:main']},
)
