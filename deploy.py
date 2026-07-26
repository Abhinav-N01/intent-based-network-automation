import yaml
import time
from netmiko import ConnectHandler

def load_intent(filepath):
    with open(filepath, 'r') as f:
        return yaml.safe_load(f)

def generate_frr_commands(router_intent):
    commands = []
    # Interfaces
    for iface, iface_data in router_intent.get('interfaces', {}).items():
        commands.append(f"interface {iface}")
        commands.append(f" ip address {iface_data['ip']}")
        commands.append(" exit")
        
    # BGP
    bgp_data = router_intent.get('bgp')
    if bgp_data:
        commands.append(f"router bgp {bgp_data['asn']}")
        commands.append(f" bgp router-id {bgp_data['router_id']}")
        for neighbor in bgp_data.get('neighbors', []):
            commands.append(f" neighbor {neighbor['ip']} remote-as {neighbor['remote_as']}")
        commands.append(" exit")
        
    return commands

def deploy_config(router_name, intent):
    conn_info = intent['connection']
    device = {
        'device_type': 'linux',
        'host': conn_info['host'],
        'port': conn_info['port'],
        'username': 'root',
        'password': 'root',
    }
    
    print(f"Connecting to {router_name} ({conn_info['host']}:{conn_info['port']})...")
    
    try:
        net_connect = ConnectHandler(**device)
        print(f"Connected to {router_name}. Pushing configuration...")
        
        # Enter vtysh configuration mode
        config_cmds = generate_frr_commands(intent)
        
        # We use vtysh to configure FRRouting
        for cmd in config_cmds:
            net_connect.send_command_timing(f"vtysh -c 'conf t' -c '{cmd}'")
            
        print(f"Configuration pushed successfully to {router_name}.")
        net_connect.disconnect()
        
    except Exception as e:
        print(f"Failed to deploy configuration to {router_name}: {e}")

def main():
    print("Loading network intent from intent.yml...")
    intent_data = load_intent('intent.yml')
    
    for router_name, router_intent in intent_data.get('routers', {}).items():
        deploy_config(router_name, router_intent)
        
    print("Deployment phase complete.")

if __name__ == "__main__":
    main()
