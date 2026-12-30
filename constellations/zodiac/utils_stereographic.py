from utils import *

def generate_stars_str_grph_3d(stars: ListOfSkypoints, proj_vals, hmg, hmg2, clearance, base_thickness_mm, radius=0.01, multiplier=1):

    star_body_list = []

    for star in stars.list_of_skypoints:

        v = get_transformed_vector(star.ra_dec_deg, proj_vals)
        x_y_z = upproject(v)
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



def get_projection_for_star(stars: SkyPoint, proj_vals, radius=0.01, thickness=1, offset=0):

    star_body_list = []

    v = get_transformed_vector(stars.ra_dec_deg, proj_vals)
    x_y_z = upproject(v)
    # S,marker,alpha = condition_magnitudes(star, hmg,hmg2)
    # plt.scatter(x_y_z[1], x_y_z[0], color="black",  s=a*(1+hmg-S), marker=marker, alpha=alpha, zorder=3)
    x=(x_y_z[1])
    y=(x_y_z[0])

    current_projected_point = Vector(y,x,z=0)
    star_circles = current_projected_point.get_star_shaped_dots(width=radius, thickness=thickness, offset=offset)
    star_body_list.append(star_circles)

    return star_body_list




def get_projection_for_lines(line: SkyLine, proj_vals, stripe_width, thickness: float, offset: float):
    v1 = get_transformed_vector(line.point_data_1.ra_dec_deg, proj_vals)
    xyz_1 = upproject(v1)

    v2 = get_transformed_vector(line.point_data_2.ra_dec_deg, proj_vals)
    xyz_2 = upproject(v2)

    x1=xyz_1[0]
    x2=xyz_2[0]
    y1=xyz_1[1]
    y2=xyz_2[1]

    start_point     = Vector(x=x1,y=y1,z=0)
    end_point       = Vector(x=x2, y=y2, z=0)

    descartes_line  = Line(start_point=start_point,end_point=end_point)

    stripes = descartes_line.get_stripes_and_dots(width=stripe_width, thickness=thickness, offset=offset)

    return stripes





        

def plot_borders_str_grph(borders: ListOfSkylines, proj_vals: ProjVals, ax):
    used_borders = []
    for idx,line in enumerate(borders.list_of_skylines):
        if idx%100 == 0:
            print(f"str_graph_borders:\t{idx/len(borders.list_of_skylines)*100:.2f}%")

        ra1_rad  = line.point_data_1.ra_dec_deg.right_ascension_deg/180*pi
        dec1_rad = line.point_data_1.ra_dec_deg.declination_deg/180*pi
        ra2_rad  = line.point_data_2.ra_dec_deg.right_ascension_deg/180*pi
        dec2_rad = line.point_data_2.ra_dec_deg.declination_deg/180*pi


        # print(f"ra1= {ra1:.3f}\tra2= {ra2:.3f}\tdec1= {dec1:.3f}\tdec2= {dec2:.3f}")

        line_not_used = [[ra1_rad,dec1_rad],[ra2_rad,dec2_rad]] not in used_borders and [[ra2_rad,dec2_rad],[ra1_rad,dec1_rad]] not in used_borders

        if line_not_used:

            used_borders.append([[ra1_rad,dec1_rad],[ra2_rad,dec2_rad]])       

            ra_diff_rad = (ra2_rad-ra1_rad)
            if abs(ra_diff_rad)>pi:
                if ra1_rad<ra2_rad:
                    ra1_rad=ra1_rad+2*pi
                else:
                    ra1_rad=ra1_rad-2*pi  
                ra_diff_rad = (ra2_rad-ra1_rad)

            dec_diff_rad = (dec2_rad-dec1_rad)
            if abs(dec_diff_rad)>pi:
                if dec1_rad<dec2_rad:
                    dec1_rad=dec1_rad+2*pi
                else:
                    dec1_rad=dec1_rad-2*pi   
                dec_diff_rad = (dec2_rad-dec1_rad)
            iteration_num = max((np.floor(abs(ra_diff_rad)/(2*np.pi)*360))+1 , (np.floor(abs(dec_diff_rad)/(2*np.pi)*360))+1)

            ra_step_rad = ra_diff_rad/iteration_num
            dec_step_rad = dec_diff_rad/iteration_num
            ra_now_rad = ra1_rad
            dec_now_rad = dec1_rad

            for i in range(int(iteration_num)):
                ra_next_rad = ra_now_rad + ra_step_rad
                dec_next_rad = dec_now_rad + dec_step_rad

                ra_dec_now_deg = RaDecDegCoord_deg(right_ascension_deg=ra_now_rad/np.pi*180,
                                                   declination_deg=dec_now_rad/np.pi*180)

                v1 = get_transformed_vector(ra_dec_now_deg, proj_vals)
                # theta_R1 = polar_upproject(v1)
                x_y_z__1 = upproject(v1)

                ra_dec_next_deg = RaDecDegCoord_deg(right_ascension_deg=    ra_next_rad/np.pi*180,
                                                    declination_deg=        dec_next_rad/np.pi*180)

                v2 = get_transformed_vector(ra_dec_next_deg, proj_vals)
                # theta_R2 = polar_upproject(v2)
                x_y_z__2 = upproject(v2)


                x1=x_y_z__1[0]
                x2=x_y_z__2[0]
                y1=x_y_z__1[1]
                y2=x_y_z__2[1]
                color="red"
                plt.plot([y1,y2],[x1,x2],linewidth=0.5,linestyle="-",alpha=1,color=color)

                ra_now_rad = ra_next_rad
                dec_now_rad = dec_next_rad


def plot_lines_str_grph(lines: ListOfSkylines, proj_vals: ProjVals, ax):
    for idx,line in enumerate(lines.list_of_skylines):
        print(f"str_grp lines:\t{idx/len(lines.list_of_skylines)*100:.2f}%")

        v1 = get_transformed_vector(line.point_data_1.ra_dec_deg, proj_vals)
        xyz_1 = upproject(v1)

        v2 = get_transformed_vector(line.point_data_2.ra_dec_deg, proj_vals)
        xyz_2 = upproject(v2)

        x1=xyz_1[0]
        x2=xyz_2[0]
        y1=xyz_1[1]
        y2=xyz_2[1]
        plt.plot([y1,y2],[x1,x2], linewidth=line.width, linestyle=line.linestyle, alpha=0.9, color=line.color, zorder=ORDER_OF_LINES)
           