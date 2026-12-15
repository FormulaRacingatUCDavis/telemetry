#include <sys/socket.h>
#include <linux/can.h>
#include <linux/can/raw.h>
#include <net/if.h>
#include <sys/ioctl.h>
#include <unistd.h>
#include <string.h>
#include <stdio.h>
#include <stdlib.h>

int can_s(const char* if_name);

int main()
{
        printf("Running CAN bridge...\n");
        fflush(stdout);

        int s1 = can_s(getenv("PCAN_INTERFACE"));
        int s2 = can_s(getenv("ECAN_INTERFACE"));

        struct can_filter rfilter[3];

        rfilter[0].can_id   = 0x60d;
        rfilter[0].can_mask = CAN_SFF_MASK;

        rfilter[1].can_id   = 0x30d;
        rfilter[1].can_mask = CAN_SFF_MASK;

        rfilter[2].can_id   = 0x30e;
        rfilter[2].can_mask = CAN_SFF_MASK;

        setsockopt(s1, SOL_CAN_RAW, CAN_RAW_FILTER, &rfilter, sizeof(rfilter));

        struct can_frame frame;
        while (1)
        {
                ssize_t nbytes = read(s1, &frame, sizeof(frame));
                nbytes = write(s2, &frame, sizeof(struct can_frame));
        }
}

int can_s(const char* if_name)
{
        int s;
        struct sockaddr_can addr;
        struct ifreq ifr;
        s = socket(PF_CAN, SOCK_RAW, CAN_RAW);

        strcpy(ifr.ifr_name, if_name);
        ioctl(s, SIOCGIFINDEX, &ifr);
        addr.can_family = AF_CAN;
        addr.can_ifindex = ifr.ifr_ifindex;
        bind(s, (struct sockaddr *)&addr, sizeof(addr));

        return s;
}