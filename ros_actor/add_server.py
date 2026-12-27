import rclpy
from example_interfaces.srv import AddTwoInts


def add(request, response):
    response.sum = request.a + request.b
    print("add", request.a, "+", request.b, "=", response.sum, flush=True)
    return response


rclpy.init()
node = rclpy.create_node("add_server")
node.create_service(AddTwoInts, "add", add)
print("add_server is ready", flush=True)
rclpy.spin(node)