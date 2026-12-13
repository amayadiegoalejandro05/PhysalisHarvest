#include <linux/videodev2.h>
#include <sys/ioctl.h>
#include <sys/mman.h>
#include <fcntl.h>
#include <poll.h>
#include <unistd.h>
#include <chrono>
#include <filesystem>
#include <fstream>
#include <iostream>
#include <iomanip>
#include <vector>
using namespace std;
int main(int argc,char** argv) {
    if(argc!=4) return 2;
    filesystem::path root=argv[2];
    int count=stoi(argv[3]), fd=open(argv[1],O_RDWR|O_NONBLOCK);
    auto fail=[](const char* step){perror(step); return 1;};
    if(fd<0) return fail("Open UVC");
    v4l2_format fmt{};
    fmt.type=V4L2_BUF_TYPE_VIDEO_CAPTURE;
    fmt.fmt.pix.width=640; fmt.fmt.pix.height=480; fmt.fmt.pix.pixelformat=V4L2_PIX_FMT_MJPEG;
    fmt.fmt.pix.field=V4L2_FIELD_ANY;
    if(ioctl(fd,VIDIOC_S_FMT,&fmt)<0) return fail("S_FMT");
    if(fmt.fmt.pix.width!=640 || fmt.fmt.pix.height!=480 || fmt.fmt.pix.pixelformat!=V4L2_PIX_FMT_MJPEG)
        return 3;
    v4l2_streamparm parm{};
    parm.type=fmt.type; parm.parm.capture.timeperframe={1,30};
    if(ioctl(fd,VIDIOC_S_PARM,&parm)<0) return fail("S_PARM");
    auto period=parm.parm.capture.timeperframe;
    cout << "V4L2 MJPG 640x480 periodo " << period.numerator << '/' << period.denominator << " s" << endl;
    v4l2_requestbuffers req{};
    req.count=4; req.type=fmt.type; req.memory=V4L2_MEMORY_MMAP;
    if(ioctl(fd,VIDIOC_REQBUFS,&req)<0 || !req.count) return fail("REQBUFS");
    vector<pair<void*,size_t>> maps;
    for(unsigned i=0;i<req.count;++i) {
        v4l2_buffer b{};
        b.type=req.type; b.memory=req.memory; b.index=i;
        if(ioctl(fd,VIDIOC_QUERYBUF,&b)<0) return fail("QUERYBUF");
        auto ptr=mmap(nullptr,b.length,PROT_READ|PROT_WRITE,MAP_SHARED,fd,b.m.offset);
        if(ptr==MAP_FAILED) return fail("mmap");
        maps.emplace_back(ptr,b.length);
        if(ioctl(fd,VIDIOC_QBUF,&b)<0) return fail("QBUF");
    }
    if(ioctl(fd,VIDIOC_STREAMON,&req.type)<0) return fail("STREAMON");
    ofstream csv(root/"rgb.csv");
    csv << fixed << setprecision(3);
    csv << unitbuf;
    csv<<"attempt,frame_index,v4l2_ms,host_monotonic_ns,bytes,flags,status\n";
    for(int i=0;(count<0 || i<count);++i) {
        pollfd p{fd,POLLIN,0};
        int ready=poll(&p,1,2500);
        v4l2_buffer b{};
        b.type=req.type; b.memory=req.memory;
        if(ready<=0 || ioctl(fd,VIDIOC_DQBUF,&b)<0) {
            csv<<i<<",,,,,,read_failed\n";
            continue;
        }
        auto ns=chrono::duration_cast<chrono::nanoseconds>(chrono::steady_clock::now().time_since_epoch()).count();
        auto payload=static_cast<const char*>(maps.at(b.index).first);
        bool valid=!(b.flags&V4L2_BUF_FLAG_ERROR) && b.bytesused>=4 && b.bytesused<=maps.at(b.index).second
            && static_cast<unsigned char>(payload[0])==0xff && static_cast<unsigned char>(payload[1])==0xd8;
        csv<<i<<','<<b.sequence<<','<<(b.timestamp.tv_sec*1000000LL+b.timestamp.tv_usec)/1000.0
           <<','<<ns<<','<<b.bytesused<<','<<b.flags<<','<<(valid?"ok":"invalid_frame")<<'\n';
        auto write=[&](const filesystem::path& path) {
            ofstream file(path,ios::binary);
            file.write(payload,b.bytesused);
        };
        if(valid && (i==30 || i==count/2 || i==count-2))
            write(root/("rgb-"+to_string(i)+".jpg"));
        if(valid && i%2==0) {
            write(root/".rgb-tmp");
            filesystem::rename(root/".rgb-tmp",root/".preview-rgb.jpg");
        }
        if(ioctl(fd,VIDIOC_QBUF,&b)<0) return fail("Requeue");
    }
    ioctl(fd,VIDIOC_STREAMOFF,&req.type);
    for(auto [ptr,len]:maps) munmap(ptr,len);
    close(fd);
}
