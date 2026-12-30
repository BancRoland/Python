import matplotlib.pyplot as plt
import numpy as np
from numpy import sin, cos, pi
import utils
import argparse
import toml
import time
import csv_read_zodiac
from utils import *
import copy
from utils_3d import *




def plot_cylindrical_stars(const_list: list[ListOfSkypoints],  proj_vals: ProjVals, hmg, hmg2, a):
    x_list=[]
    y_list=[]
    S_list=[]
    alpha_list=[]

    # star_color="orange"
    star_color2="black"
    star_color="black"
    for list_elem in const_list:
        for i,star in enumerate(list_elem.list_of_skypoints):


            ra_dec_coord = RaDecDegCoord_deg(
            right_ascension_deg=star.ra_dec_deg.right_ascension_deg,
            declination_deg=star.ra_dec_deg.declination_deg
            )

            v = get_transformed_vector(ra_dec_coord, proj_vals)
            
            x_y_z = cylindrical_project(v)

            S,marker,alpha = condition_magnitudes(star,hmg,hmg2)
            s=a*(1+hmg-S)
            x=x_y_z[0]
            y=x_y_z[1]

            if x<0:
                x=x+2*np.pi
            
            if marker == ".":
                S_list.append(s)

                x_list.append(x)
                y_list.append(y)
                alpha_list.append(alpha)
            else:
                plt.scatter(x, y, color=star_color,  s=s, marker=marker, alpha=alpha, zorder=ORDER_OF_STARS_MAJOR)  
                plt.scatter(x-2*pi, y, color=star_color,  s=s, marker=marker, alpha=alpha, zorder=ORDER_OF_STARS_MAJOR) 


    plt.scatter(x_list, y_list, color=star_color2,  s=S_list, marker=".", alpha=alpha_list, zorder=ORDER_OF_STARS_MINOR)
    # plt.scatter(x_y_z[0]+2*pi, x_y_z[1], color="black",  s=a*(1+hmg-S), marker=marker, alpha=alpha, zorder=3)
    plt.scatter(x_list-2*pi*np.ones(len(x_list)), y_list, color=star_color2,  s=a*(1+hmg-S), marker=marker, alpha=alpha_list, zorder=ORDER_OF_STARS_MINOR)
    # y.append(x_y_z[1])
    # x.append(x_y_z[0])

ecliptic_color="#ddddddff"
def plot_cylindrical_ecliptic(const_list: list[ListOfSkypoints], proj_vals: ProjVals, hmg,hmg2,a):
    x_list=[]
    y_list=[]
    S_list=[]
    alpha_list=[]

    star_color="orange"
    star_color2="black"
    for list_elem in const_list:
        for i,star in enumerate(list_elem.list_of_skypoints):

            ra_dec_coord = RaDecDegCoord_deg(
            right_ascension_deg=star.ra_dec_deg.right_ascension_deg,
            declination_deg=star.ra_dec_deg.declination_deg
            )

            v = get_transformed_vector(ra_dec_coord, proj_vals)
            x_y_z = cylindrical_project(v)

            S,marker,alpha = condition_magnitudes(star,hmg,hmg2)
            s=a*(1+hmg-S)
            x=x_y_z[0]
            y=x_y_z[1]

            if x<0:
                x=x+2*np.pi
            
            S_list.append(s)

            x_list.append(x)
            y_list.append(y)
            alpha_list.append(alpha)

    x_wrapped = np.concatenate([np.array(x_list) - 2*np.pi, x_list])
    y_wrapped = np.concatenate([y_list, y_list])

    idx = np.argsort(x_wrapped)

    x_list = x_wrapped[idx]
    y_list = y_wrapped[idx]


    # plt.scatter(x_list, y_list, color=star_color2,  s=1, marker=".", alpha=1, zorder=5)
    
    for i in range(len(x_list)-1):
        plt.plot([x_list[i],x_list[i+1]],[y_list[i],y_list[i+1]],linewidth=1.0,linestyle="-",alpha=1,color=ecliptic_color,zorder=ORDER_OF_ECLIPTIC_LINE)



def plot_cylindrical_equinox(const_list: list[ListOfSkypoints], proj_vals: ProjVals, hmg,hmg2,a):
    star_color=ecliptic_color

    for list_elem in const_list:
        for i,star in enumerate(list_elem.list_of_skypoints):

            ra_dec_coord = RaDecDegCoord_deg(
            right_ascension_deg=star.ra_dec_deg.right_ascension_deg,
            declination_deg=star.ra_dec_deg.declination_deg
            )

            v = get_transformed_vector(ra_dec_coord, proj_vals)
            x_y_z = cylindrical_project(v)

            S=1
            lw = 1.5
            x=x_y_z[0]
            y=x_y_z[1]

            if x<0:
                x=x+2*np.pi
            
            plt.scatter(x, y, color=star_color,  s=S, marker="o", alpha=1, zorder=ORDER_OF_STARS_MAJOR,linewidths=lw)   # <— skinny!)  
            plt.scatter(x-2*pi, y, color=star_color,  s=S, marker="o", alpha=1, zorder=ORDER_OF_STARS_MAJOR,linewidths=lw)   # <— skinny!) 



def plot_cylindrical_lines(lines: ListOfSkylines, proj_vals: ProjVals, *,Break_line=0):
    
    segmentation_flag = False
    lines_to_print_list=[]
    # alpha_list=[]
    width_list=[]
    for idx,line in enumerate(lines.list_of_skylines):
        if idx%10 == 0:
            print(f"cylindrical lines:\t{idx/len(lines.list_of_skylines)*100:.2f}%")

        v1 = get_transformed_vector(line.point_data_1.ra_dec_deg, proj_vals)
        xyz_1 = cylindrical_project(v1)


        v2 = get_transformed_vector(line.point_data_2.ra_dec_deg, proj_vals)
        xyz_2 = cylindrical_project(v2)

        x1=xyz_1[0]
        x2=xyz_2[0]
        y1=xyz_1[1]
        y2=xyz_2[1]

        if abs(x1-x2)>np.pi:    
            segmentation_flag = True
            print("FLAG!!!")

        lines_to_print_list.append([[x1,x2],[y1,y2]])
        width_list.append(line.width)
        # alpha_list.append(alpha)


    for idx,lines_to_print in enumerate(lines_to_print_list):

        x1 = lines_to_print[0][0]       
        x2 = lines_to_print[0][1]
        y1 = lines_to_print[1][0]
        y2 = lines_to_print[1][1]

        if segmentation_flag:
            if x1<0:
                x1=x1+2*np.pi
            if x2<0:
                x2=x2+2*np.pi

        teasing_lines = False

        width=width_list[idx]
        if width == "1":
            width=0.6  
        else:
            width = 0.4

        if teasing_lines:
            # R=0.02
            R=0.0
            
            v1 = np.array([x1,y1,0])
            v2 = np.array([x2,y2,0])
            if abs_vector(v1-v2)> 2*R:
                v3 = norm_vector(v2-v1)*R
                v10 = v1 + v3
                v20 = v2 - v3

                x1,y1,_ = disolve_vector(v10)
                x2,y2,_ = disolve_vector(v20)

                plt.plot([x1,x2],[y1,y2],linewidth=width,linestyle=line.linestyle ,alpha=1,color=line.color,zorder=ORDER_OF_LINES)
        else:   
            plt.plot([x1,x2],[y1,y2],linewidth=width,linestyle=line.linestyle, alpha=1,color=line.color,zorder=ORDER_OF_LINES)


def plot_cylindrical_borders(border_line_list: ListOfSkylines, proj_vals: ProjVals, used_borders_list):
    # used_borders=[]
    crossing_border_flag = False
    break_flag = False
    segmented_lines_to_print_list=[]
    possibly_broken_lines_list=[]
    unsegmented_lines_to_print_list=[]
    current_constellation_used_lines=[]

    for border_line in (border_line_list.list_of_skylines):
        
        v1 = get_transformed_vector(border_line.point_data_1.ra_dec_deg, proj_vals)
        xyz_1 = cylindrical_project(v1)

        v2 = get_transformed_vector(border_line.point_data_2.ra_dec_deg, proj_vals)
        xyz_2 = cylindrical_project(v2)

        x1=xyz_1[0]
        x2=xyz_2[0]
        y1=xyz_1[1]
        y2=xyz_2[1]

        if abs(x1-x2)>np.pi:    
            break_flag = True
            print("FLAG!!!")

        possibly_boken_line = [x1,x2],[y1,y2]

        possibly_broken_lines_list.append(possibly_boken_line)
    
    for possibly_boken_line in possibly_broken_lines_list:

        x1 = possibly_boken_line[0][0]       
        x2 = possibly_boken_line[0][1]
        y1 = possibly_boken_line[1][0]
        y2 = possibly_boken_line[1][1]

        if break_flag:
            if x1<0:
                x1=x1+2*np.pi
            if x2<0:
                x2=x2+2*np.pi

        unsegmented_line = [x1,x2],[y1,y2]

        unsegmented_lines_to_print_list.append(unsegmented_line)

        
        if is_not_yet_used_line(unsegmented_line,used_borders_list):
            
            used_borders_list.append(unsegmented_line)  
            current_constellation_used_lines.append(unsegmented_line)




    for line_coordinate in current_constellation_used_lines:
        x_coordinates = line_coordinate[0]+np.random.random(2)/20*0
        y_coordinates = line_coordinate[1]+np.random.random(2)/20*0
        
        plt.plot(x_coordinates, y_coordinates, linewidth=0.5, linestyle="-", alpha=1, color="red", zorder=ORDER_OF_BORDES)






from utils import *




def generate_stars_cyl_3d(stars: ListOfSkypoints, proj_vals, hmg, hmg2, clearance, base_thickness_mm, radius=0.01, multiplier=1):

    star_body_list = []

    for star in stars.list_of_skypoints:

        v = get_transformed_vector(star.ra_dec_deg, proj_vals)
        x_y_z = cylindrical_project(v)
        # S,marker,alpha = condition_magnitudes(star, hmg,hmg2)
        # plt.scatter(x_y_z[1], x_y_z[0], color="black",  s=a*(1+hmg-S), marker=marker, alpha=alpha, zorder=3)
        x=(x_y_z[1])
        y=(x_y_z[0])

        current_projected_point = Vector(y,x,z=0)
        star_circles = current_projected_point.get_dots(width=radius)
        star_circles.multiply_with_scalar(multiplier)
        # star_circles.just_plot_dont_show()

        star_polygon = Polygon(star_circles.points)
        # star_polygon = star_polygon.buffer(-clearance)
        star_body = trimesh.creation.extrude_polygon(star_polygon, height = base_thickness_mm*2)
        star_body_list.append(star_body)

    combined_star_body = trimesh.boolean.union(star_body_list, engine="manifold")
    return combined_star_body




def is_this_linestack_segmented(line_list: ListOfSkylines, proj_vals):

    for sl in line_list.list_of_skylines:
        descartes_line = get_projection_for_lines(sl, proj_vals)
        x1 = descartes_line.start_point.x
        x2 = descartes_line.end_point.x

        if abs(x1-x2)>180.0:    
            return True

    return False




#TODO: szóval ki kéne találni, hogy lehet egy csillagképről összességében megállapítani, hogy az darabolt-e. ennek az eredényét egyesével beadni az egyes részek rajzolóinak, hogy úgy készüljenek, 
# különben lehet olyan, hogy a kép egyik oldalán van a border, 
# másikon a csillagok, harmadikon meg a lineok
def generate_stars_linestack(stars: ListOfSkypoints) -> ListOfSkylines:
    out: ListOfSkylines = ListOfSkylines([])
    out_list=[]
    line_list = []
    for s1 in stars.list_of_skypoints:
        for s2 in stars.list_of_skypoints:
            line = SkyLine(point_data_1=s1, point_data_2=s2)
            # line_list.append(line)
            # print(line)
            out_list.append(line)
            # out.list_of_skylines.extend(line)
    # print_this = ListOfSkylines(line_list)
    # print_this.print_points()
    out.list_of_skylines=out_list
    return out


def is_this_star_formation_segmented(stars: ListOfSkypoints, proj_vals):
    stars_linestack: ListOfSkylines = generate_stars_linestack(stars)
    stars_seg_flag = is_this_linestack_segmented(stars_linestack, proj_vals)
    return stars_seg_flag


def is_this_contellation_segmented(borders, constellation_lines, stars: ListOfSkypoints, proj_vals, constellation):
    border_segmentation_flag = is_this_linestack_segmented(borders, proj_vals)
    lines_seg_flag = is_this_linestack_segmented(constellation_lines, proj_vals)
    stars_seg_flag = is_this_star_formation_segmented(stars, proj_vals)

    return border_segmentation_flag or stars_seg_flag or lines_seg_flag





                

def get_layer_polygon(piece: OnePieceOfPuzzle, scale_multilier, clearance):
    layer = copy.deepcopy(piece.border)
    layer.multiply_with_scalar(scale_multilier)
    layer_contour_polygon = Polygon(layer.i_want_to_make_polygon())
    layer_contour_polygon = layer_contour_polygon.buffer(-clearance)

    return layer_contour_polygon


def get_body(layer_contour__polygon, height, union_list = [], translation_val = 0):
    black_layer__body           = trimesh.creation.extrude_polygon(layer_contour__polygon, height = height)
    black__body                 = trimesh.boolean.union([*union_list, black_layer__body], engine="manifold")
    black__body.apply_translation([0, 0, translation_val])

    return black__body


