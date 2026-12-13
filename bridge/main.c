#include <sys/socket.h>
#include <linux/can.h>
#include <linux/can/raw.h>
#include <net/if.h>
#include <sys/ioctl.h>
#include <unistd.h>
#include <string.h>
#include <stdio.h>

#include "cm200_db.h"
#include "fe13_db.h"

int main()
{
        printf("Running CAN bridge...\n");
        fflush(stdout);

        // Create socket
        int s;
        struct sockaddr_can addr;
        struct ifreq ifr;
        s = socket(PF_CAN, SOCK_RAW, CAN_RAW);

        // Bind socket to CAN interface
        strcpy(ifr.ifr_name, "vcan0" );
        ioctl(s, SIOCGIFINDEX, &ifr);
        addr.can_family = AF_CAN;
        addr.can_ifindex = ifr.ifr_ifindex;
        bind(s, (struct sockaddr *)&addr, sizeof(addr));

        // Filter CAN messages
        struct can_filter rfilter[1];
        rfilter[0].can_id   = 0x123;
        rfilter[0].can_mask = CAN_SFF_MASK;
        setsockopt(s, SOL_CAN_RAW, CAN_RAW_FILTER, &rfilter, sizeof(rfilter));

        // Read CAN messages
        struct can_frame frame;
        while (1)
        {
                ssize_t nbytes = read(s, &frame, sizeof(frame));

                if (nbytes < 0)
                {
                        perror("read");
                        close(s);
                        return 1;
                }

                if (nbytes != sizeof(frame)) {
                fprintf(stderr, "Incomplete CAN frame\n");
                continue;
                }

                printf("Received CAN message: ID=0x%03X, DLC=%u, Data=",
                frame.can_id & CAN_SFF_MASK, frame.len);

                for (int i = 0; i < frame.len; i++)
                {
                        printf("%02X ", frame.data[i]);
                }

                printf("\n");
                fflush(stdout);
        }
}