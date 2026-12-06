#!/usr/bin/env python3
"""
Republica /scan en /scan_restamped con la marca de tiempo atrasada unos milisegundos.

Motivo: lidar_simulator marca cada scan con la hora actual, unos ms DESPUES de la
ultima TF odom->base_link publicada por kobuki_simulator. Para AMCL el scan queda
"en el futuro" respecto a la TF disponible, y el filtro de mensajes de tf2 tiene
que esperar la siguiente TF. En Nav2 Humble esa espera termina bloqueando el buffer
de TF de AMCL despues de recibir la pose inicial: AMCL deja de actualizarse, la
transformacion world_map->odom queda congelada y bt_navigator falla con
"Lookup would require extrapolation into the past".

Atrasando la marca de tiempo del scan, la TF necesaria ya esta disponible cuando
el scan llega y AMCL lo procesa de inmediato.
"""
import rclpy
from rclpy.node import Node
from rclpy.qos import qos_profile_sensor_data
from rclpy.duration import Duration
from rclpy.time import Time
from sensor_msgs.msg import LaserScan


class ScanRestamper(Node):

    def __init__(self):
        super().__init__('scan_restamper')
        self.declare_parameter('time_offset', 0.05)  # [s]
        self.offset = Duration(seconds=self.get_parameter('time_offset').value)
        self.pub = self.create_publisher(LaserScan, '/scan_restamped', 10)
        self.create_subscription(LaserScan, '/scan', self.callback, qos_profile_sensor_data)

    def callback(self, msg):
        msg.header.stamp = (Time.from_msg(msg.header.stamp) - self.offset).to_msg()
        self.pub.publish(msg)


def main():
    rclpy.init()
    node = ScanRestamper()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass


if __name__ == '__main__':
    main()
