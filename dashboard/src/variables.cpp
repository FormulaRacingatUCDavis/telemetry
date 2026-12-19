#include <algorithm>
#include "variables.h"

namespace dashboard
{
    Variables* Variables::instance()  {
            static Variables _instance;
            return &_instance;
    }

    Variables::Variables(QObject *parent) : QObject(parent) // Initialize base class
    { 
        // put stuff here if need to start something at class object construction which is when the dashboard starts to run
    }
    

    /* 
    * right now the structure is that we have getter and setter functions
    * the getter functions are what the qml files call to get their needed values
    * the setter functions are what we use in the code to set the values from the can stuff
    * in the setter functions we have the emit changed functions so that whenever we update a variable by setting it 
    *  the qml gets notfied and calls the getter again to update 
    */

    // defining getter classes
    int Variables::mph() { 
        return m_mph; 
    }

    QString Variables::vehiclestate() {
        return m_vehiclestate;
    }
    QString Variables::vehiclestate_color() {
        return m_vehiclestate_color;
    }

    int Variables::soc() {
        return m_soc;
    }

    int Variables::mctemp() {
        return m_mctemp;
    }
    QString Variables::mctemp_color() {
        return m_mctemp_color;
    }

    double Variables::glvv() {
        return m_glvv;
    }
    QString Variables::glvv_color() {
        return m_glvv_color;
    }

    QString Variables::shutdowncircuit() {
        return m_shutdowncircuit;
    }

    QString Variables::mcfault() {
        return m_mcfault;
    }

    int Variables::packtemp() {
        return m_packtemp;
    }

    int Variables::motortemp() {
        return m_motortemp;
    }

    double Variables::accumpower() {
        return m_accumpower;
    }

    int Variables::overtake() {
        return m_overtake;
    }

    int Variables::torquelimit() {
        return m_torquelimit;
    }

    int Variables::launchcontrol() {
        return m_launchcontrol;
    }

    bool Variables::torquelimitPopupVisible() {
        return m_torquelimitPopupVisible;
    }

    bool Variables::launchcontrolPopupVisible() {
        return m_launchcontrolPopupVisible;
    }

    bool Variables::faultPopupVisible() {
        return m_faultPopupVisible;
    }

    QString Variables::dashboardpage() {
        return m_dashboardpage;
    }

    bool Variables::loggerindicator() {
        return m_loggerindicator;
    }

    bool Variables::errormode() {
        return m_errormode;
    }
/* LAPTIME TO ADD
    double Variables::curr_lap_time() {
        return (double) std::chrono::duration_cast<std::chrono::seconds>(std::chrono::nanoseconds(curr_lap_time_ns)).count();
    }

    double Variables::best_lap_time() {
        return (double) std::chrono::duration_cast<std::chrono::seconds>(std::chrono::nanoseconds(best_lap_time_ns)).count();
    }

    double Variables::prev_lap_time() {
        return (double) std::chrono::duration_cast<std::chrono::seconds>(std::chrono::nanoseconds(prev_lap_time_ns)).count();
    }
*/

    // defining setter classes
    void Variables::setmph(int speed) {
        if (m_mph != speed) { 
            m_mph = speed;
            emit mphChanged(); // Notify QML
        }
    }

    void Variables::setvehiclestate(int state, bool bms) {
        if (state == prevstate) {
            return;
        }

        m_errormode = false;

        if (bms == false && !bms_error) {
            switch (state) {
                case 0:
                    m_vehiclestate = "LV";
                    m_vehiclestate_color = green;
                    hidePopup(0); 
                    break;
                case 1:
                    m_vehiclestate = "PRECHARGE";
                    m_vehiclestate_color = green;
                    hidePopup(0);
                    break;
                case 2:
                    m_vehiclestate = "HV";
                    m_vehiclestate_color = green;
                    hidePopup(0);
                    break;
                case 3:
                    m_vehiclestate = "DRIVE";
                    m_vehiclestate_color = green;
                    hidePopup(0);
                    break;
                case 5:
                    m_vehiclestate = "STARTUP";
                    m_vehiclestate_color = green;
                    hidePopup(0);
                    break;
                case 129:
                    m_vehiclestate = "DRV FRM LV";
                    m_vehiclestate_color = red;
                    showEventPopUp(0);
                    break;
                case 130:
                    m_vehiclestate = "PRE TM OUT";
                    m_vehiclestate_color = red;
                    showEventPopUp(0);
                    break;
                case 131:
                    m_vehiclestate = "BR NOT PRS";
                    m_vehiclestate_color = red;
                    showEventPopUp(0);
                    break;
                case 132:
                    m_vehiclestate = "HV OFF DRV";
                    m_vehiclestate_color = red;
                    showEventPopUp(0);
                    break;
                case 133:
                    m_vehiclestate = "SNSR DSCRP";
                    m_vehiclestate_color = red;
                    showEventPopUp(0);
                    break;
                case 134:
                    m_vehiclestate = "BSPD TRIPD";
                    m_vehiclestate_color = yellow;
                    showEventPopUp(0);
                    break;
                case 135:
                    m_vehiclestate = "SHTDWN OPN";
                    m_vehiclestate_color = red;
                    showEventPopUp(0);
                    break;
                case 136:
                    m_vehiclestate = "UNCALIBRTD";
                    m_vehiclestate_color = yellow;
                    showEventPopUp(0);
                    break;
                case 137:
                    m_vehiclestate = "HARD BSPD";
                    m_vehiclestate_color = red;
                    showEventPopUp(0);
                    break;
                case 138:
                    m_vehiclestate = "MC FAULT";
                    m_vehiclestate_color = red;
                    showEventPopUp(0);
                    break;
                default:
                    std::cout << "bms false" << state << std::endl;
                    m_vehiclestate = "YO WTF?";
                    m_vehiclestate_color = red;
                    m_errormode = true;
                    showEventPopUp(0);
                    break;
            }
        }
        if (bms == true) {
            if (state == 0) {
                if (bms_error) {
                    bms_error = false;

                } else {
                return;
                }

            }
            bms_error = true;
        
            switch (state) {
                case 2:
                    m_vehiclestate = "BMS TEMP OVER";
                    m_vehiclestate_color = red;
                    showEventPopUp(0);
                    break;
                case 4:
                    m_vehiclestate = "BMS TEMP UNDER";
                    m_vehiclestate_color = red;
                    showEventPopUp(0);
                    break;
                case 8:
                    m_vehiclestate = "OVERVOLT";
                    m_vehiclestate_color = red;
                    showEventPopUp(0);
                    break;
                case 16:
                    m_vehiclestate = "UNDERVOLT";
                    m_vehiclestate_color = red;
                    showEventPopUp(0);
                    break;
                case 32:
                    m_vehiclestate = "OPEN WIRE";
                    m_vehiclestate_color = red;
                    showEventPopUp(0);
                    break;
                case 64:
                    m_vehiclestate = "MISMATCH";
                    m_vehiclestate_color = red;
                    showEventPopUp(0);
                    break;
                case 128:
                    m_vehiclestate = "SPI FAULT";
                    m_vehiclestate_color = red;
                    showEventPopUp(0);
                    break;
                default:
                    std::cout << "bms true" << state << std::endl;
                    m_vehiclestate = "YO WTF?";
                    m_vehiclestate_color = red;
                    m_errormode = true;
                    showEventPopUp(0);
                    break;
            }
        }
        prevstate = state;
        emit vehiclestateChanged();
        emit vehiclestate_colorChanged();
        emit errormodeChanged();
    }

    void Variables::setsoc(int charge) {
        if (m_soc != charge) {
            m_soc = charge;
            emit socChanged();
        }
    }

    void Variables::setmctemp(int tempA, int tempB, int tempC) {
        int max_temp = std::max({tempA, tempB, tempC});
        if (m_mctemp != max_temp) {
            m_mctemp = max_temp;
            if (m_mctemp < 45) {
                m_mctemp_color = green;
            } else if (m_mctemp < 50) {
                m_mctemp_color = yellow;
            } else {
                m_mctemp_color = red;
            }
            emit mctempChanged();
            emit mctemp_colorChanged();
        }
    }

    void Variables::setglvv(double volt) {
        if (m_glvv != volt) {
            m_glvv = volt;
            if (m_glvv > 10) {
                m_glvv_color = green;
            } else if (m_glvv > 9) {
                m_glvv_color = yellow;
            } else {
                m_glvv_color = red;
            }
            emit glvvChanged();
            emit glvv_colorChanged();
        }
    }

    void Variables::setshutdowncircuit(std::string flippedswitch) {
        QString qswitch = QString::fromStdString(flippedswitch);
        if (m_shutdowncircuit != qswitch) {
            m_shutdowncircuit = qswitch;
            emit shutdowncircuitChanged();
        }
    }

    void Variables::setmcfault(uint32_t fault, bool post) {
        if (fault == prevfault) {
            return;
        }

        m_errormode = false;

        if (post) {
            switch (fault) {
                case ((uint32_t) pow(2, 0)):
                    m_mcfault = "Hardware Gate/Desaturation";
                    break;
                case ((uint32_t) pow(2, 1)):
                    m_mcfault = "HW Overcurrent";
                    break;
                case ((uint32_t) pow(2, 2)):
                    m_mcfault = "Accelerator Shorted";
                    break;
                case ((uint32_t) pow(2, 3)):
                    m_mcfault = "Accelerator Open";
                    break;
                case ((uint32_t) pow(2, 4)):
                    m_mcfault = "Curr Sensor Lo";
                    break;
                case ((uint32_t) pow(2, 5)):
                    m_mcfault = "Curr Sensor Hi";
                    break;
                case ((uint32_t) pow(2, 6)):
                    m_mcfault = "Module Temp Lo";
                    break;
                case ((uint32_t) pow(2, 7)):
                    m_mcfault = "Module Temp Hi";
                    break;
                case ((uint32_t) pow(2, 8)):
                    m_mcfault = "Ctrl PCB Temp Lo";
                    break;
                case ((uint32_t) pow(2, 9)):
                    m_mcfault = "Ctrl PCB Temp Hi";
                    break;
                case ((uint32_t) pow(2, 10)):
                    m_mcfault = "Gate Drive PCB Temp Low";
                    break;
                case ((uint32_t) pow(2, 11)):
                    m_mcfault = "Gate Drive PCB Temp Hi";
                    break;
                case ((uint32_t) pow(2, 12)):
                    m_mcfault = "5V Sense Volt Lo";
                    break;
                case ((uint32_t) pow(2, 13)):
                    m_mcfault = "5V Sense Volt Hi";
                    break;
                case ((uint32_t) pow(2, 14)):
                    m_mcfault = "12V Sense Volt Lo";
                    break;
                case ((uint32_t) pow(2, 15)):
                    m_mcfault = "12V Sense Volt Hi";
                    break;
                case ((uint32_t) pow(2, 16)):
                    m_mcfault = "2.5V Sense Volt Lo";
                    break;
                case ((uint32_t) pow(2, 17)):
                    m_mcfault = "2.5V Sense Volt Hi";
                    break;
                case ((uint32_t) pow(2, 18)):
                    m_mcfault = "1.5V Sense Volt Lo";
                    break;
                case ((uint32_t) pow(2, 19)):
                    m_mcfault = "1.5V Sense Volt Hi";
                    break;
                case ((uint32_t) pow(2, 20)):
                    m_mcfault = "DC Bus Volt Hi";
                    break;
                case ((uint32_t) pow(2, 21)):
                    m_mcfault = "DC Bus Volt Lo";
                    break;
                case ((uint32_t) pow(2, 22)):
                    m_mcfault = "Precharge Timeout";
                    break;
                case ((uint32_t) pow(2, 23)):
                    m_mcfault = "Precharge Volt Fail";
                    break;
                case ((uint32_t) pow(2, 24)):
                    m_mcfault = "EEPROM Checksum Invalid";
                    break;
                case ((uint32_t) pow(2, 25)):
                    m_mcfault = "EEPROM Data Out of Range";
                    break;
                case ((uint32_t) pow(2, 26)): 
                    m_mcfault = "EEPROM Update Req";
                    break;
                case ((uint32_t) pow(2, 27)):
                    m_mcfault = "Reserved";
                    break;
                case ((uint32_t) pow(2, 28)):
                    m_mcfault = "Gate Drive Init";
                    break;
                case ((uint32_t) pow(2, 29)):
                    m_mcfault = "Reserved";
                    break;
                case ((uint32_t) pow(2, 30)):
                    m_mcfault = "Brake Shorted";
                    break;
                case ((uint32_t) pow(2, 31)):
                    m_mcfault = "Brake Open";
                    break;
                default:
                    m_mcfault = "YO WTF?";
                    m_errormode = true;
                    break;
            }
        } else {
            switch (fault) {
                case ((uint32_t) pow(2, 0)):
                    m_mcfault = "Motor Overspeed";
                    break;
                case ((uint32_t) pow(2, 1)):
                    m_mcfault = "Overcurrent fault";
                    break;
                case ((uint32_t) pow(2, 2)):
                    m_mcfault = "Overvolt fault";
                    break;
                case ((uint32_t) pow(2, 3)):
                    m_mcfault = "Inverter Overtemp";
                    break;
                case ((uint32_t) pow(2, 4)):
                    m_mcfault = "Accelerator Input Shorted";
                    break;
                case ((uint32_t) pow(2, 5)):
                    m_mcfault = "Accelerator Input Open";
                    break;
                case ((uint32_t) pow(2, 6)):
                    m_mcfault = "Direction Command Fault";
                    break;
                case ((uint32_t) pow(2, 7)):
                    m_mcfault = "Inverter Response Timeout";
                    break;
                case ((uint32_t) pow(2, 8)):
                    m_mcfault = "Hardware Gate/Desaturation";
                    break;
                case ((uint32_t) pow(2, 9)):
                    m_mcfault = "Hardware Overcurrent";
                    break;
                case ((uint32_t) pow(2, 10)):
                    m_mcfault = "Undervolt";
                    break;
                case ((uint32_t) pow(2, 11)):
                    m_mcfault = "CAN Cmd Msg Lost";
                    break;
                case ((uint32_t) pow(2, 12)):
                    m_mcfault = "Motor Overtemp";
                    break;
                case ((uint32_t) pow(2, 13)):
                    m_mcfault = "Reserved";
                    break;
                case ((uint32_t) pow(2, 14)):
                    m_mcfault = "Reserved";
                    break;
                case ((uint32_t) pow(2, 15)):
                    m_mcfault = "Reserved";
                    break;
                case ((uint32_t) pow(2, 16)):
                    m_mcfault = "Brake Input Shorted";
                    break;
                case ((uint32_t) pow(2, 17)):
                    m_mcfault = "Brake Input Open";
                    break;
                case ((uint32_t) pow(2, 18)):
                    m_mcfault = "Module A Overtemp";
                    break;
                case ((uint32_t) pow(2, 19)):
                    m_mcfault = "Module B Overtemp";
                    break;
                case ((uint32_t) pow(2, 20)):
                    m_mcfault = "Module C Overtemp";
                    break;
                case ((uint32_t) pow(2, 21)):
                    m_mcfault = "PCB Overtemp";
                    break;
                case ((uint32_t) pow(2, 22)):
                    m_mcfault = "GDB1 Overtemp";
                    break;
                case ((uint32_t) pow(2, 23)):
                    m_mcfault = "GDB2 Overtemp";
                    break;
                case ((uint32_t) pow(2, 24)):
                    m_mcfault = "GDB3 Overtemp";
                    break;
                case ((uint32_t) pow(2, 25)):
                    m_mcfault = "Curr Sensor fault";
                    break;
                case ((uint32_t) pow(2, 26)):
                    m_mcfault = "Gate Driver Overvolt";
                    break;
                case ((uint32_t) pow(2, 27)):
                    m_mcfault = "Reserved";
                    break;
                case ((uint32_t) pow(2, 28)):
                    m_mcfault = "Hardware Overvolt";
                    break;
                case ((uint32_t) pow(2, 29)):
                    m_mcfault = "Reserved";
                    break;
                case ((uint32_t) pow(2, 30)):
                    m_mcfault = "Resolver Fault";
                    break;
                case ((uint32_t) pow(2, 31)):
                    m_mcfault = "Reserved";
                    break;
                default:
                    m_mcfault = "YO WTF?";
                    m_errormode = true;
                    break;
            }
        }
        prevfault = fault;
        emit mcfaultChanged();
        emit errormodeChanged();
    }

    void Variables::setpacktemp(int temp) {
        if (m_packtemp != temp) {
            m_packtemp = temp;
            emit packtempChanged();
        }
    }

    void Variables::setmotortemp(int temp) {
        if (m_motortemp != temp) {
            m_motortemp = temp;
            emit motortempChanged();
        }
    }

    void Variables::setaccumpower(double power) {
        if (m_accumpower != power) {
            m_accumpower = power;
            emit accumpowerChanged();
        }
    }

    void Variables::setovertake(int status) {
        if (m_overtake != status) {
            m_overtake = status;
            emit overtakeChanged();
        }
    }

    void Variables::settorquelimit(int limit) {
        if (m_torquelimit >= limit+2 || m_torquelimit <= limit-2) {
            m_torquelimit = limit;
            if (m_torquelimit >= prev_knob1_val+20 || m_torquelimit <= prev_knob1_val-20) {
                showEventPopUp(1);
            }
            emit torquelimitChanged();
        }
    }

    void Variables::setlaunchcontrol(int param) {
        if (m_launchcontrol >= param+2 || m_launchcontrol <= param-2) {
            m_launchcontrol = param;
            if (m_launchcontrol >= prev_knob2_val+20 || m_launchcontrol <= prev_knob2_val-20) {
                showEventPopUp(2);
            }
            emit launchcontrolChanged();
        }
    }

    void Variables::showEventPopUp(int which) {
        switch (which) {
            case 0:
                if (!m_faultPopupVisible) {
                    m_faultPopupVisible = true;
                    hidePopup(1);
                    hidePopup(2);
                    emit faultPopupVisibleChanged();
                    break;
                }
            
            case 1:
                if (!m_torquelimitPopupVisible && !m_faultPopupVisible) {
                    m_torquelimitPopupVisible = true;
                    prev_knob1_val = torquelimit();
                    hidePopup(2);
                    emit torquelimitPopupVisibleChanged();
                    break;
                }

            case 2:
                if (!m_launchcontrolPopupVisible && !m_faultPopupVisible) {
                    m_launchcontrolPopupVisible = true;
                    prev_knob2_val = launchcontrol();
                    hidePopup(1);
                    emit launchcontrolPopupVisibleChanged();
                    break;
                }
        }
    }
    void Variables::hidePopup(int which) {
        switch (which) {
            case 0:
                if (m_faultPopupVisible) {
                    m_faultPopupVisible = false;
                    prev_vehicle_state = vehiclestate();
                    emit faultPopupVisibleChanged();
                    break;
                }
            
            case 1:
                if (m_torquelimitPopupVisible) {
                    m_torquelimitPopupVisible = false;
                    prev_knob1_val = torquelimit();
                    emit torquelimitPopupVisibleChanged();
                    break;
                }

            case 2:
                if (m_launchcontrolPopupVisible) {
                    m_launchcontrolPopupVisible = false;
                    prev_knob2_val = launchcontrol();
                    emit launchcontrolPopupVisibleChanged();
                    break;
                }
        }
    }

    void Variables::setdashboardpage(int page) {
        QString qpage = "drive.qml";
        if (page == 1) {
            qpage = "debug.qml";
        } else if (page == 2) {
            qpage = "practice.qml";
            // driver_practice_init(); // start the lap time timer when practice mode opened
        }
        if (m_dashboardpage != qpage) {
            m_dashboardpage = qpage;
            emit dashboardpageChanged();
        }
    } 

    void Variables::setloggerindicator(bool status) {
        if (m_loggerindicator != status) {
            m_loggerindicator = status;
            emit loggerindicatorChanged();
        }
    }
/* LAPTIME TO ADD
    // private xsens functions

    // update current coordinates from the Xsens
    void Variables::update_curr_coordinates() { // TODO get coords from Xsens through USB or UART
        curr_latitude = 404; // xsens_latitude
        curr_longitude = 404; // xsens_longitude
    }

    // updates curr_lap_time_ns and prev_ns
    void Variables::update_curr_lap_time() {
        // get the time now then get that time from epoch then converts it into nanoseconds then gets the count and cast it into uint64_t
        uint64_t curr_ns = (uint64_t) std::chrono::duration_cast<std::chrono::nanoseconds>(std::chrono::system_clock::now().time_since_epoch()).count();

        uint64_t ns_passed = curr_ns - prev_ns;

        prev_ns = curr_ns;

        curr_lap_time_ns += ns_passed;
        emit curr_lap_timeChanged();
    }

    // true if car is within starting area, false otherwise 
    bool Variables::within_starting_area() {
        // feet = 364,320 x Degrees (degrees of latitude / longitude)
        return (abs(curr_latitude - start_latitude) <= (tolerance_feet / 364320.0)) && 
               (abs(curr_longitude- start_longitude) <= (tolerance_feet / 364320.0));
    }

    // Should be called once when driver starts practice mode (at starting line)
    void Variables::driver_practice_init() { // TODO get coordinates from Xsens over USB or UART
        start_latitude = 404; // xsens_latitude
        start_longitude = 404; // xsens_longitude

        curr_latitude = 404; // xsens_latitude
        curr_longitude = 404; // xsens_longitude

        curr_lap_time_ns = 0;
    }

    // Should be called regularly after start coordinates have been initialized
    void Variables::driver_practice_update() {
        switch (driver_practice_state) {

            case LapState::STARTING:
                if (!within_starting_area()) {
                    // start recording lap time once they leave the starting area (begin their run)
                    driver_practice_state = LapState::IN_LAP;
                    prev_ns = std::chrono::duration_cast<std::chrono::nanoseconds>(std::chrono::system_clock::now().time_since_epoch()).count();
                }
                
                break;
            
            case LapState::IN_LAP:
                update_curr_coordinates();
                update_curr_lap_time();

                if (within_starting_area()) {
                    // driver is now finishing a lap (currently crossing start line)
                    driver_practice_state = LapState::FINISHING_LAP;
                }

                break;
            
            case LapState::FINISHING_LAP:
                update_curr_coordinates();
                update_curr_lap_time();

                if (!within_starting_area()) {
                    // driver just finished a lap, calculate some lap data now
                    //  TODO write ns_to_s(curr_lap_time_ns) and other lap data to somewhere?
                    // TODO originally wanted to show temporarily on dash display

                    double time_diff_sec = (double) std::chrono::duration_cast<std::chrono::seconds>(std::chrono::nanoseconds(curr_lap_time_ns -  best_lap_time_ns)).count();

                    if (curr_lap_time_ns < best_lap_time_ns) {
                        best_lap_time_ns = curr_lap_time_ns;
                        emit best_lap_timeChanged();
                    }

                    prev_lap_time_ns = curr_lap_time_ns; // curr becomes previous
                    emit prev_lap_timeChanged();
                    
                    // reset the lap time
                    curr_lap_time_ns = 0;
                    emit curr_lap_timeChanged();


                    // start recording next lap
                    driver_practice_state = LapState::IN_LAP;
                }  
                break;

            default:
                // should not possible, but just in case, reset back to starting
                driver_practice_state = LapState::STARTING;
        }
        emit curr_lap_timeChanged();
    }
*/
}