FROM frrouting/frr:v8.5.1

RUN apk add --no-cache openssh \
    && ssh-keygen -A \
    && echo 'root:root' | chpasswd \
    && echo "PermitRootLogin yes" >> /etc/ssh/sshd_config

# Start SSH daemon before the default entrypoint
# The entrypoint in FRR image handles FRR startup. We will create a wrapper.
COPY entrypoint-wrapper.sh /entrypoint-wrapper.sh
RUN chmod +x /entrypoint-wrapper.sh

ENTRYPOINT ["/entrypoint-wrapper.sh"]
