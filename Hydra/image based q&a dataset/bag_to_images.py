#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import os
import argparse
import cv2
import rosbag
from sensor_msgs.msg import Image
from cv_bridge import CvBridge

def main():
    """Extract images from multiple topics in a ROS bag."""
    parser = argparse.ArgumentParser(description="Extract images from a ROS bag.")
    parser.add_argument("bag_file", help="Input ROS bag.")
    parser.add_argument("output_dir", help="Output directory.")

    args = parser.parse_args()

    # Define topics
    topics = {
        "left": "/tesse/left_cam/rgb/image_raw",
        "right": "/tesse/right_cam/rgb/image_raw",
        "seg": "/tesse/seg_cam/rgb/image_raw",
    }

    print(f"Extracting images from {args.bag_file} into {args.output_dir}")

    # Create output directories for each camera
    for cam in topics.keys():
        os.makedirs(os.path.join(args.output_dir, cam), exist_ok=True)

    bag = rosbag.Bag(args.bag_file, "r")
    bridge = CvBridge()
    
    counts = {"left": 0, "right": 0, "seg": 0}

    for topic, msg, t in bag.read_messages(topics=topics.values()):
        try:
            cv_img = bridge.imgmsg_to_cv2(msg, desired_encoding="bgr8")

            # Identify the camera
            cam_name = [key for key, val in topics.items() if val == topic][0]
            count = counts[cam_name]

            # Save the image
            filename = os.path.join(args.output_dir, cam_name, f"{cam_name}_{count:06d}.png")
            cv2.imwrite(filename, cv_img)

            print(f"Wrote {filename}")
            counts[cam_name] += 1

        except Exception as e:
            print(f"Error processing {topic}: {e}")

    bag.close()

if __name__ == '__main__':
    main()
