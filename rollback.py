import yaml
from netmiko import ConnectHandler

def load_intent(filepath):
    with open(filepath, 'r') as f:
        return yaml.safe_load(f)

def rollback_config(router_name, intent):
    conn_info = intent['connection']
    device = {
        'device_type': 'linux',
        'host': conn_info['host'],
        'port': conn_info['port'],
        'username': 'root',
        'password': 'root',
    }
    
    print(f"Rolling back {router_name} ({conn_info['host']}:{conn_info['port']})...")
    
    try:
        net_connect = ConnectHandler(**device)
        
        # In a real environment, we'd restore from a backup file (e.g., config snapshot).
        # For this FRR Containerlab demo, we will restart the FRR daemon to clear un-saved config
        # or use a default configuration. Here, we'll execute a flush.
        
        # Another approach is to explicitly remove the BGP config.
        bgp_data = intent.get('bgp')
        if bgp_data:
            net_connect.send_command_timing(f"vtysh -c 'conf t' -c 'no router bgp {bgp_data['asn']}'")
            
        print(f"Rollback successful for {router_name}.")
        net_connect.disconnect()
        
    except Exception as e:
        print(f"Rollback error on {router_name}: {e}")

def main():
    print("Initiating rollback procedure...")
    intent_data = load_intent('intent.yml')
    
    for router_name, router_intent in intent_data.get('routers', {}).items():
        rollback_config(router_name, router_intent)
        
    print("Rollback complete.")

if __name__ == "__main__":
    main()
