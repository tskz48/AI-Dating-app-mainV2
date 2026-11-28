import axios from 'axios';
import { useEffect, useState, useRef } from 'react';
import { View, Text, Image, TextInput, TouchableOpacity, Keyboard, TouchableWithoutFeedback, StyleSheet, FlatList, Pressable, Platform, Modal } from 'react-native';
import {LinearGradient} from 'expo-linear-gradient'
import { KeyboardAvoidingView} from 'react-native-keyboard-controller'
import Feather from '@expo/vector-icons/Feather';
import { ActivityIndicator } from 'react-native';
import { Animated, Easing } from 'react-native';
import { SafeAreaView, SafeAreaProvider } from 'react-native-safe-area-context';
import { useFocusEffect } from '@react-navigation/native';
import { useCallback } from 'react';



export default function Chat(){

  const [messages, SetMessages] = useState([]);
  const [UserInput, SetUserInput] = useState('')
  const flatListRef = useRef(null)
  const [isGenerating, setIsGenerating] = useState(false);
  const [isResponding, setIsResponding] = useState(false);
  const [selectedImage, setSelectedImage] = useState(null);
  const [history, setHistory] = useState([]);

  const generateImage = async () => {


  if (isGenerating) {
    return;
  }
  setIsGenerating(true);

  try {
    const response = await axios.post(
      'http://192.168.1.133:8000/generate-image',
      {},
      { timeout: 300000 }
    );

    const imageUri = `data:image/png;base64,${response.data.image_base64}`;

    SetMessages(previousMessages => [...previousMessages, 

         {
        id: `${Date.now()}-image`,
        sender: 'maya',
        imageUri: imageUri,
        timestamp: Date.now()
      }
    ])

  } catch (error) {
    console.error("Image generation failed:", error);
  } finally {
    setIsGenerating(false);
  }
};


  useEffect(() => {
     setTimeout(() => {
      flatListRef.current?.scrollToEnd({ animated: true });
    }, 100);

  }, [messages]);


  const getMessages = async () => {

  try {

    const response = await axios.get(
      'http://192.168.1.133:8000/get-messages/'
    );

    const savedMessages = response.data.map(message => ({

      id: `db-${message.id}`,

      sender: message.sender,

      text: message.text,

      imageUri: message.image_base64
        ? `data:image/png;base64,${message.image_base64}`
        : null,

      timestamp: message.timestamp
        ? new Date(message.timestamp).getTime()
        : Date.now()

    }));

    SetMessages(savedMessages);

    setHistory(
      savedMessages
        .filter(message =>
          !message.imageUri &&
          message.text &&
          (message.sender === 'User' || message.sender === 'maya')
        )
        .map(message => ({
          role: message.sender === 'User' ? 'user' : 'assistant',
          content: message.text
        }))
    );

  } catch (error) {

    console.error("Error retrieving messages:", error);

  }

};

useFocusEffect(
  useCallback(() => {
    getMessages();
  }, [])
);


   const saveMessage = async (sender, text) => {
  try {
    const response = await axios.post(
      'http://192.168.1.133:8000/save-message',
      {
        sender: sender,
        text: text
      }
    );

    console.log(response.data);

  } catch (error) {
    console.error('Error saving message:', error);
  }
};



   const getMayaResponse = async () => {

    if (!UserInput.trim()){

       
      return;
    }

    setIsResponding(true);
 

    SetMessages(previousMessages => [...previousMessages,

      {id: Date.now().toString(),
        sender: 'User',
        text:UserInput,
        timestamp: Date.now()
      }


    ]);

    await saveMessage('User', UserInput);

     SetUserInput('')

     

      try {
  const response = await axios.post('http://192.168.1.133:8000/maya',
  
  {message:UserInput,
   history: history.slice(-10)
  }
   

  )

  setHistory(prev => [
        ...prev,
        { role: "user", content: UserInput },
        { role: "assistant", content: response.data.reply}
    ]);

  SetMessages(PreviousMessages => [...PreviousMessages,

    {id: (Date.now() + 1).toString(),
    sender:'maya',
    text:response.data.reply,
    timestamp: Date.now()
    }
  ]);

  await saveMessage('maya', response.data.reply);

}   catch (error) {
    console.error('Error fetching Maya response:', error)
  }

   finally {

    setIsResponding(false);


   }

    };


    const RenderMessage = ({item, index}) => {
       const isUser = item.sender === 'User';

       const currentDate = new Date(item.timestamp);

       const showDate =
          index === 0 ||
           currentDate.toDateString() !==
           new Date(messages[index - 1].timestamp).toDateString();

       return (

        <>
        {showDate && (
      <View style={styles.dateContainer}>
        <Text style={styles.dateText}>
          {currentDate.toLocaleDateString('en-GB', {
            weekday: 'long',
            day: 'numeric',
            month: 'long',
            year: 'numeric'
          })}
        </Text>
      </View>
    )}

        <View style = {[styles.messageRow, isUser ? styles.userMessageRow : styles.mayaMessageRow]}

        >

          <View style = {[styles.messageBubble, isUser ? styles.userBubble : styles.mayaBubble, item.imageUri && { padding: 0, backgroundColor: 'transparent' }]}
          >

          {item.imageUri ? (

            <Pressable onPress={() => setSelectedImage(item.imageUri)}>
            <Image
            source = {{uri: item.imageUri}}
            style = {{width: 250, height: 250, borderRadius: 12}}
          
           />

           </Pressable>

          ) :

            ( <Text style = {styles.messageText}>

              {item.text}
            </Text>

            

            )}

              <Text style={{fontSize: 10, color: '#777', textAlign: 'right', marginTop: 4}}>
          {new Date(item.timestamp).toLocaleTimeString([], {
            hour: '2-digit',
            minute: '2-digit'
          })}
        </Text>

            </View>

            </View>

            </>







       )
 



    }


return (

  <>

  <View style={{ flex: 1, backgroundColor: '#f0f2f5' }}>

  
  <KeyboardAvoidingView
    style= {styles.container}
    behavior="translate-with-padding"
    automaticOffset={true}
    >

  
  
      <LinearGradient
      style={{ flex: 1 }}
      colors={['#0f0c29', '#302b63', '#24243e']}
    >
    <FlatList
    ref = {flatListRef}
    style = {{ flex: 1, width: '100%'}}
    data = {messages}
    renderItem={RenderMessage}
    keyExtractor = {item => item.id}
    contentContainerStyle={styles.messageList}
    keyboardDismissMode = "on-drag"

      />

    </LinearGradient>

 
  
    <View style ={styles.inputContainer}>
      
    <TextInput style = {styles.input} placeholder= 'Type a message...' value={UserInput} onChangeText={SetUserInput} placeholderTextColor = "#9690A6" onSubmitEditing = {getMayaResponse} onBlur = {() => {if (!UserInput.trim()) {SetUserInput('')};}} />

      <TouchableOpacity
    style={[styles.iconButton, styles.imageButton, isGenerating && {opacity: 0.5}]}
    onPress={generateImage}
    disabled={isGenerating}
    accessibilityLabel="Generate image"
  >
 <Feather name="image" size={22} color="#8542D8" />


  </TouchableOpacity>

    <TouchableOpacity style = {[styles.iconButton, styles.sendButton, isResponding && { opacity: 0.5}]} onPress = {getMayaResponse} disabled={isGenerating} accessibilityLabel="Send message">

    <Feather name="send" size={22} color="white" />


    </TouchableOpacity>
    </View>

  
  </KeyboardAvoidingView>

  </View>


    <Modal
      visible={selectedImage !== null}
      transparent={true}
      animationType="fade"
      statusBarTranslucent={true}
      onRequestClose={() => setSelectedImage(null)}
    >
       <SafeAreaProvider>
      <SafeAreaView style={styles.modalContainer}>
      <Pressable
          style={styles.closeButton}
          onPress={() => setSelectedImage(null)}
          accessibilityLabel="Close image"
        >
          <Feather name="x" size={28} color="white" />
        </Pressable>

        {selectedImage && (
          <Image
            source={{ uri: selectedImage }}
            style={styles.modalImage}
            resizeMode="contain"
          />
        )}
        </SafeAreaView>
        </SafeAreaProvider>
        </Modal>

        </>

);

}


const styles = StyleSheet.create ({


  dateContainer: {
  alignItems: 'center',
  marginVertical: 15
},

dateText: {
  color: '#FFFFFF',
  backgroundColor: '#49416F',
  paddingHorizontal: 14,
  paddingVertical: 6,
  borderRadius: 15,
  overflow: 'hidden',
  fontSize: 12,
  fontWeight: '500'
},



 
  GradientStyle: {

    flex: 1
  },


 container: {
    flex: 1
  },

  messageList: {
    paddingHorizontal: 12,
    paddingVertical: 15,
    justifyContent: 'flex-end',
    flexGrow: 1,
    paddingBottom: 20,
  },


  messageRow: {
    width: '100%',
    marginVertical: 4,
    flexDirection: 'column',
  },

  userMessageRow: {
    alignItems: 'flex-end'
  },

  mayaMessageRow: {
    alignItems: 'flex-start'
  },

  messageBubble: {
    maxWidth: '80%',
    paddingHorizontal: 12,
    paddingVertical: 9,
    borderRadius: 14
  },

  userBubble: {
    backgroundColor: 'white'
  },

  mayaBubble: {
    backgroundColor: 'white'
  },

  messageText: {
    fontSize: 16,
    color: '#111'
  },

  inputContainer: {
    flexDirection: 'row',
    alignItems: 'center',
    paddingHorizontal: 12,
    paddingVertical: 10,
    backgroundColor: '#f0f2f5',
    borderTopWidth: 1,
    borderTopColor: '#E1DFE9'
  },

  input: {
  flex: 1,
  height: 46,
  backgroundColor: '#FFFFFF',
  borderRadius: 23,
  paddingHorizontal: 16,
  fontSize: 15,
  color: '#242038',
  borderWidth: 1,
  borderColor: '#E1DFE9'
},

  iconButton: {
  marginLeft: 8,
  width: 44,
  height: 44,
  borderRadius: 22,
  justifyContent: 'center',
  alignItems: 'center'
},

imageButton: {
  backgroundColor: '#E8DCFF'
},

sendButton: {
  backgroundColor: '#A259FF'
},

  sendText: {
    color: 'white',
    fontWeight: '600'
  },

  modalContainer: {
  flex: 1,
  backgroundColor: 'rgba(0, 0, 0, 0.95)'
},

modalImage: {
  flex: 1,
  width: '100%'
},

closeButton: {
  alignSelf: 'flex-end',
  padding: 16
},


})