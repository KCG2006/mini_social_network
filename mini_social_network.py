import os
from dotenv import find_dotenv, load_dotenv
import psycopg2

load_dotenv(find_dotenv())

host=os.getenv("LOCAL_HOST")
dbname = os.getenv("DB_NAME")
user = os.getenv("USER")
password = os.getenv("PASSWORD")

print(host, dbname, user, password)


conn = psycopg2.connect(
    host=host,
    dbname=dbname,
    user=user,
    password=password
)
cur = conn.cursor()

# -----------------------------------------------create table users, likes, follows, posts--------------------------------------------------------

# create users table
cur.execute("""CREATE TABLE IF NOT EXISTS users(
    user_id SERIAL PRIMARY KEY,
    name VARCHAR(100), 
    age INT, 
    email VARCHAR(50));
""")

#create table follows
#follower: the person who follows someone else
# followee: the person who is followed
cur.execute("""CREATE TABLE IF NOT EXISTS follows(
    follower_id INT REFERENCES users(user_id) ON DELETE CASCADE,
    followee_id INT REFERENCES users(user_id) ON DELETE CASCADE, 
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (follower_id, followee_id)
    );
""")

#create table posts
# ON DELETE CASCADE makes sure that when a user_id is deleted, all their posts are deleted too
cur.execute("""CREATE TABLE IF NOT EXISTS posts(
    post_id SERIAL PRIMARY KEY ,
    user_id INT REFERENCES users(user_id) ON DELETE CASCADE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    );
""")

#create likes table
cur.execute("""CREATE TABLE IF NOT EXISTS likes(
    user_id INT REFERENCES users(user_id) ON DELETE CASCADE,
    post_id INT REFERENCES posts(post_id) ON DELETE CASCADE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (user_id, post_id)
    );
""")

# --------------------------------------------CREATE FEATURES FOR OUR MINI SOCIAL MEDIA !!! ------------------------------------------------------

#                  --------FOR USERS: CREATE USER, READ USER, UPDATE USER INFO, DELETE USER, SEARCH USER BY NAME -------

def create_user(name, age, email):
    cur.execute("""
    INSERT INTO users (name, age, email) 
    VALUES (%s, %s, %s);
    """, (name, age, email))
    conn.commit()
#i will assume that we want to read user from user_id, not name, like instagram where we have user_id
def read_user(user_id):
    cur.execute("""
    SELECT * FROM users 
    WHERE user_id = %s;
    """, (user_id,))
    return cur.fetchone()
#this one is little tricky, i just assume that we need to modify all features of a user (name, age, email)
def update_user(user_id, name, age, email):
    cur.execute("""
    UPDATE users 
    SET name = %s, age = %s, email = %s
    WHERE user_id = %s;
    """, (name, age, email, user_id))
    conn.commit()

#this is when you delete your account, or you are banned from the social media
def delete_user(user_id):
    cur.execute("""
    DELETE FROM users 
    WHERE user_id = %s;
    """, (user_id, ))
    conn.commit()

# this is when you go on the search bar and search for a name, in this project i'll keep it simple and assume that there is no typo and all lowercase
def search_user_by_name(name):
    cur.execute("""
    SELECT * FROM users 
    WHERE name = %s;
    """, (name.lower(),))
    return cur.fetchall()

#            -------FOR POSTS: CREATE POST, VIEW ALL POSTS OF A USER, SEE POSTS FROM YOUR FOLLOWING USERS, SHOW 10 POSTS -------

#define function to create post (need only owner_id, maybe "content" in the future)
def create_post(user_id):
    cur.execute("""
    INSERT INTO posts (user_id) 
    VALUES (%s);
    """, (user_id,))
    conn.commit()
#this function is to view all posts of a user user_id
def view_all_posts(user_id):
    cur.execute("""
    SELECT * FROM posts 
    WHERE user_id=%s;
    """, (user_id, ))
    return cur.fetchall()
# see your following users' posts (or any user) if possible ^^
def see_posts_your_following_users(user_id):
    """your_id: your account
        user_id: your following user account

        return: all posts of that user_id that you follow"""
    cur.execute("""
    SELECT * FROM follows
    INNER JOIN posts
        ON follows.followee_id = posts.user_id
    WHERE follows.follower_id = %s;
                """, (user_id,))
    return cur.fetchall()

# show 10 posts of who??
def show_10_posts():
    pass

#           --------FOR FOLLOWS: FOLLOW SOMEONE, UNFOLLOW SOMEONE, LIST THE PEOPLE YOU FOLLOW, RECOMMEND USERS YOU DON'T FOLLOW YET -------

def follow_someone(follower_id, followee_id):
    cur.execute("""
    INSERT INTO follows (follower_id, followee_id)
    VALUES (%s, %s);
    """, (follower_id, followee_id))
    conn.commit()
def unfollow_someone(follower_id, followee_id):
    cur.execute("""
    DELETE FROM follows
    WHERE follower_id = %s AND followee_id = %s
    """, (follower_id, followee_id))
    conn.commit()
# list people you folliwng and their information
def list_the_people_you_follow(user_id):
    cur.execute("""
    SELECT * FROM follows
    INNER JOIN users
        ON follows.followee_id = users.user_id
    WHERE follows.follower_id = %s
    """, (user_id,))
    return cur.fetchall()

#            --------FOR LIKES: LIKE A POST, UNLIKE A POST, COUNT HOW MANY LIKES A POST HAS, SHOW WHICH USERS WHO LIKED IT-------

#user_id who liked the post
def like_post(user_id, post_id):
    cur.execute("""
    INSERT INTO likes (user_id, post_id) 
    VALUES (%s, %s);
    """, (user_id, post_id))
    conn.commit()
# a user_id who unliked the post
def unlike_post(user_id, post_id):
    cur.execute("""
    DELETE FROM likes
    WHERE user_id = %s AND post_id = %s;
    """, (user_id, post_id))
    conn.commit()
#count number of likes of a post
def count_likes(post_id):
    cur.execute("""
    SELECT COUNT(post_id) FROM likes
    WHERE post_id = %s;
    """, (post_id, ))
    return cur.fetchone()[0] #fetchone return a tuyple (count,) so we want [0]
#show user_id andn their information
def show_users_who_like(post_id):
    cur.execute("""
    SELECT user_id FROM likes
    INNER JOIN users
        ON likes.user_id = users.user_id
    WHERE post_id  = %s;
    """, (post_id,))
    return cur.fetchall()

if __name__ == "__main__":

    #example
    user1 = create_user("Khang", 19, "khang123@gmail.com")
    user2 = create_user("Bob", 20, "bob123@gmail.com")

    #if user1 follows user2
    follow_someone(user1, user2)

    #if we want user1 information
    read_user(1)

    #delete user1
    #delete_user(1)

    create_post(1)

    #user2 like user1's post
    like_post(2, 1)

    #show number of likes of post1
    count_likes(1)

    conn.commit()
    cur.close()
    conn.close()