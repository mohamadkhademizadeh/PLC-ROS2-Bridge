import rclpy, yaml, time, threading
from rclpy.node import Node
from std_msgs.msg import Bool, Int16, UInt16, Float32
from pymodbus.client import ModbusTcpClient

TYPE_MAP = {
    'bool': ('bool', Bool),
    'int16': ('int16', Int16),
    'uint16': ('uint16', UInt16),
    'float32': ('float32', Float32),
}

class Tag:
    def __init__(self, cfg, node: Node):
        self.name = cfg['name']
        self.source = cfg['source']
        self.address = int(cfg['address'])
        self.type = cfg['type']
        self.scale = float(cfg.get('scale', 1.0))
        topic = cfg['topic']
        _, msg = TYPE_MAP[self.type]
        self.pub = node.create_publisher(msg, topic, 10)
        self.node = node

    def publish(self, value):
        typ, msg = TYPE_MAP[self.type]
        if typ == 'bool':
            m = msg(data=bool(value))
        elif typ == 'int16':
            m = msg(data=int(value))
        elif typ == 'uint16':
            m = msg(data=int(value))
        elif typ == 'float32':
            m = msg(data=float(value) * self.scale)
        self.pub.publish(m)

class PLCBridge(Node):
    def __init__(self, mapping_path, host, port, period_ms=200):
        super().__init__('plc_bridge')
        self.mapping = yaml.safe_load(open(mapping_path, 'r'))
        self.host = host or self.mapping.get('plc', {}).get('host', '127.0.0.1')
        self.port = int(port or self.mapping.get('plc', {}).get('port', 502))
        self.period = float(self.mapping.get('poll', {}).get('period_ms', period_ms))/1000.0
        self.tags = [Tag(t, self) for t in self.mapping.get('tags', [])]
        self.client = ModbusTcpClient(self.host, port=self.port)
        ok = self.client.connect()
        if not ok:
            self.get_logger().warn(f"Could not connect to PLC {self.host}:{self.port} (will retry on reads)")
        self.timer = self.create_timer(self.period, self.on_timer)
        self.get_logger().info(f"PLC bridge started -> {self.host}:{self.port}, {len(self.tags)} tags, {self.period}s period")

    def on_timer(self):
        if not self.client.connected:
            self.client.connect()
        for t in self.tags:
            try:
                if t.source == 'holding':
                    rr = self.client.read_holding_registers(t.address, 2 if t.type=='float32' else 1)
                    if not rr.isError():
                        if t.type == 'float32':
                            raw = (rr.registers[0] << 16) | rr.registers[1]
                            import struct
                            val = struct.unpack('!f', raw.to_bytes(4, 'big'))[0]
                        else:
                            val = rr.registers[0]
                        t.publish(val)
                elif t.source == 'input':
                    rr = self.client.read_input_registers(t.address, 1)
                    if not rr.isError():
                        t.publish(rr.registers[0])
                elif t.source == 'coil':
                    rr = self.client.read_coils(t.address, 1)
                    if not rr.isError():
                        t.publish(int(rr.bits[0]))
                elif t.source == 'discrete':
                    rr = self.client.read_discrete_inputs(t.address, 1)
                    if not rr.isError():
                        t.publish(int(rr.bits[0]))
            except Exception as e:
                self.get_logger().warn(f"Read error {t.name}@{t.address}: {e}")

def main():
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument('--mapping', default='configs/mapping.yaml')
    ap.add_argument('--plc_host', default=None)
    ap.add_argument('--plc_port', default=None)
    args = ap.parse_args()
    rclpy.init()
    node = PLCBridge(args.mapping, args.plc_host, args.plc_port)
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()
