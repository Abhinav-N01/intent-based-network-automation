import yaml
import sys
from netmiko import ConnectHandler

def load_intent(filepath):
    with open(filepath, 'r') as f:
        return yaml.safe_load(f)

def verify_bgp(net_connect, neighbor_ip):
    # Get BGP summary using vtysh
    output = net_connect.send_command("vtysh -c 'show ip bgp summary'")
    
    # We look for the neighbor IP in the output and check if it's established
    # A simple check is that the state/PfxRcd column should be a number, not 'Active' or 'Idle'
    lines = output.split('\n')
    for line in lines:
        if neighbor_ip in line:
            # Check the last column for state
            parts = line.split()
            state = parts[-1]
            if state.isdigit():
                return True
            else:
                print(f"  BGP session with {neighbor_ip} is in state: {state}")
                return False
                
    print(f"  BGP neighbor {neighbor_ip} not found in output.")
    return False

def verify_interface(net_connect, interface, ip):
    output = net_connect.send_command(f"vtysh -c 'show interface {interface}'")
    if "Interface is up" in output and ip.split('/')[0] in output:
        return True
    print(f"  Interface {interface} verification failed.")
    return False

def verify_config(router_name, intent):
    conn_info = intent['connection']
    device = {
        'device_type': 'linux',
        'host': conn_info['host'],
        'port': conn_info['port'],
        'username': 'root',
        'password': 'root',
    }
    
    print(f"Verifying {router_name} ({conn_info['host']}:{conn_info['port']})...")
    
    try:
        net_connect = ConnectHandler(**device)
        
        # Verify interfaces
        for iface, iface_data in intent.get('interfaces', {}).items():
            if not verify_interface(net_connect, iface, iface_data['ip']):
                return False
                
        # Verify BGP
        bgp_data = intent.get('bgp')
        if bgp_data:
            for neighbor in bgp_data.get('neighbors', []):
                if not verify_bgp(net_connect, neighbor['ip']):
                    return False
                    
        print(f"Validation successful for {router_name}.")
        net_connect.disconnect()
        return True
        
    except Exception as e:
        print(f"Verification error on {router_name}: {e}")
        return False

def main():
    print("Loading network intent from intent.yml...")
    intent_data = load_intent('intent.yml')
    
    all_passed = True
    for router_name, router_intent in intent_data.get('routers', {}).items():
        if not verify_config(router_name, router_intent):
            all_passed = False
            
    if all_passed:
        print("ALL VERIFICATIONS PASSED!")
        sys.exit(0)
    else:
        print("VERIFICATION FAILED! Triggering Rollback...")
        # Trigger rollback script here
        import rollback
        rollback.main()
        sys.exit(1)

if __name__ == "__main__":
    main()
