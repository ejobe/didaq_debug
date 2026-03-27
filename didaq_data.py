import didaq_debug
import didaq_adc_config
import time

'''Handle simple didaq data acquisition
    --> Board should be configured (clocks, adcs, etc) prior
'''

class didaqData:
    def __init__(self):
        self.fpga = didaq_debug.DidaqDebugSerial()
        self.adc  = didaq_adc_config.ADCconfig()

    def jesdRxEn(self, en=True):
        header_addr=[0x01,0x08,0x00,(0x10 << self.fpga.BYTE_ADDRESS_BITSHIFT)]
        if en==True:
            self.fpga.write(header_addr, [[0x00,0x00,0x1F, 0xFF]])
        else:
            self.fpga.write(header_addr, [[0x00,0x00,0x00, 0x00]])

    def jesdStatus(self):
        header_addr=[0x01,0x08,0x00,(0x13 << self.fpga.BYTE_ADDRESS_BITSHIFT)]
        regval=self.fpga.read(header_addr, 1)
        return regval
    

    def jesdCoreRegisterRead(self, core=0):
        ''' core: 0,1, link 0-11
        '''
        
        if core == 0:
            for j in range(6):
                header_addr=[0x01,0x08,0x00,0x12 << self.fpga.BYTE_ADDRESS_BITSHIFT]
                self.fpga.write(header_addr, [[0x00,0x00,0x00, j & 0xFF]])


                header_addr=[0x01,0x0A,0x00,0x00]
                for i in range(24):
                    header_addr[3] = (i << self.fpga.BYTE_ADDRESS_BITSHIFT)
                
                    print(j,i,header_addr,self.fpga.read(header_addr,1))



    def fifoFlush(self):
        header_addr=[0x01,0x08,0x00,(0x0E << self.fpga.BYTE_ADDRESS_BITSHIFT)]
        self.fpga.write(header_addr, [[0x00,0x00,0x00, 0x00]]) #set to 0
        self.fpga.write(header_addr, [[0x00,0x00,0x00, 0x02]]) #flush
        self.fpga.write(header_addr, [[0x00,0x00,0x00, 0x00]]) #not self-clearing

    def fifoCapture(self, startstop=0):
        header_addr=[0x01,0x08,0x00,(0x0E << self.fpga.BYTE_ADDRESS_BITSHIFT)]
        if startstop == 0: #stop
            self.fpga.write(header_addr, [[0x00,0x00,0x00, 0x00]])
        else: #start
            self.fpga.write(header_addr, [[0x00,0x00,0x00, 0x01]])

    def fifoStatus(self):
        header_addr=[0x01,0x08,0x00,(0x0F << self.fpga.BYTE_ADDRESS_BITSHIFT)]
        regval=self.fpga.read(header_addr, 1)
        return regval
    

if __name__=='__main__':
    acq = didaqData()
    acq.jesdRxEn(False)

    while(True):
        time.sleep(5)
        acq.fifoFlush()
        acq.fifoFlush()
        acq.jesdRxEn(True)
        acq.adc.adcSyncSE(0)
        #acq.jesdCoreRegisterRead()
        time.sleep(1)
        acq.adc.getJesdStatus()
        for i in range(6):
            acq.adc.adcSpiBusSel(i)
            acq.adc.getJesdStatus()
        print(acq.adc.jesd_stat)
        print(acq.jesdStatus())

        acq.fifoFlush()
        print(acq.fifoStatus())
        acq.fifoCapture(1)
        acq.fifoCapture(0)

        print(acq.jesdStatus())
        print(acq.fifoStatus())
        time.sleep(5)
        acq.jesdRxEn(False)
