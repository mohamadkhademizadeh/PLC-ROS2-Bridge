# PLC-ROS2-Bridge

A lightweight **Modbus/TCP ↔ ROS 2** bridge:
- Polls PLC **holding/input registers** and **coils** → publishes on ROS 2 topics (std_msgs).
- Exposes **ROS 2 services** to write coils/registers (`/plc/write_coil`, `/plc/write_register`).
- YAML **mapping config**: define tags, addresses, datatypes, scaling, and target ROS topics.
- Includes a **Modbus simulator** for local testing.

> Built for ROS 2 Humble. Perfect for showcasing controls + robotics integration.

---

## Quickstart

```bash
# 1) Set PLC IP/port and tag mappings
vim configs/mapping.yaml

# 2) Run modbus simulator (optional)
python3 scripts/sim_modbus.py --host 0.0.0.0 --port 5020

# 3) Run the bridge (local ROS2)
colcon build --symlink-install
source install/setup.bash
ros2 launch plc_bridge plc_bridge.launch.py mapping:=configs/mapping.yaml plc_host:=127.0.0.1 plc_port:=5020
```

### Docker
```bash
cd docker
docker build -f Dockerfile.ros2 -t plc-ros2-bridge ..
xhost +local:  # if you later visualize
docker run --rm --net=host plc-ros2-bridge
```

### Topics & Services
- Publishes topics from mapping (e.g., `/plc/temp_c` → `std_msgs/Float32`).
- Services:
  - `/plc/write_coil` (`plc_bridge/srv/WriteCoil`): address, value
  - `/plc/write_register` (`plc_bridge/srv/WriteRegister`): address, value

---

## Mapping YAML
```yaml
plc:
  host: 127.0.0.1
  port: 502
poll:
  period_ms: 200
tags:
  - name: temp_c
    type: float32         # bool|int16|uint16|float32
    source: holding       # holding|input|coil|discrete
    address: 0            # register/coil offset
    scale: 0.1
    topic: /plc/temp_c
  - name: motor_on
    type: bool
    source: coil
    address: 1
    topic: /plc/motor_on
```

